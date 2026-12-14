# SPDX-License-Identifier: MIT
"""omamobile-mobile-network (the Mobile network page's backend) against
made-up sitd states and settings: the view it prints, "No modem" without
the stack, and that changes go to the right commands. Run by test/all."""
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
TOOL = HERE.parent / 'bin' / 'omamobile-mobile-network'
loader = importlib.machinery.SourceFileLoader('omamobile_mobile_network', str(TOOL))
spec = importlib.util.spec_from_loader('omamobile_mobile_network', loader)
mn = importlib.util.module_from_spec(spec)
loader.exec_module(mn)

CONF = dict(apn='auto', attach_apn='auto', roaming=True)


def state(**modem):
    base = dict(stage='running', registration='home', tech='LTE', operator='Example', plmn='00101',
                operator_name='Example', voice=True, sms=True, data=True,
                sim=dict(state='ready', pin_retries=3, puk_retries=10, pin_lock='off'),
                apn=dict(value='internet.example', source='carrier-database', attach='internet.example',
                         attach_source='same'), data_available=True)
    base.update(modem)
    return dict(modem=base, calls=[], sms=dict(unread=0))


class Describe(unittest.TestCase):
    def test_registered(self):
        v = mn.describe(True, state(), CONF, True)
        self.assertEqual((v['carrier'], v['registration'], v['tech'], v['signal']), ('Example', 'home', 'LTE', -1))
        self.assertEqual(v['data'], dict(enabled=True, up=True, available=True))
        self.assertEqual(v['apn'], dict(in_use='internet.example', source='carrier-database', configured='auto',
                                        attach_in_use='internet.example', attach_source='same',
                                        attach_configured='auto'))
        self.assertEqual(v['sim'], dict(state='ready', pin_lock='off'))
        self.assertEqual(v['roaming'], dict(now=False, allowed=True))

    def test_no_stack_and_not_running(self):
        self.assertFalse(mn.describe(False, None, CONF, False)['installed'])
        v = mn.describe(True, None, CONF, False)
        self.assertEqual((v['installed'], v['running']), (True, False))

    def test_signal_from_modemmanager_only_when_recent(self):
        self.assertEqual(mn.describe(True, state(), CONF, True, dict(SignalQuality=(70, True)))['signal'], 70)
        self.assertEqual(mn.describe(True, state(), CONF, True, dict(SignalQuality=(70, False)))['signal'], -1)

    def test_unregistered_shows_no_carrier_and_no_apn_means_unavailable(self):
        v = mn.describe(True, state(registration='searching', data=False, data_available=False,
                                    apn=dict(value='', source='none')), dict(apn='auto', attach_apn='auto', roaming=False), False)
        self.assertEqual((v['carrier'], v['tech'], v['data']['available'], v['roaming']['allowed']),
                         ('', '', False, False))

    def test_modem_switch(self):
        self.assertIsNone(mn.describe(True, None, CONF, False)['modem'])
        sw = dict(available=True, enabled=False, running=True, started=True, provisioned=True,
                  sleep_blocked=True, restart_needed=True, extra='x')
        want = dict(sw)
        del want['extra']
        self.assertEqual(mn.describe(True, state(), CONF, True, switch=sw)['modem'], want)
        # An older helper without "available": the page hides the switch.
        self.assertFalse(mn.describe(True, state(), CONF, True, switch=dict(enabled=True))['modem']['available'])

    def test_no_identifiers_in_the_view(self):
        text = json.dumps(mn.describe(True, state(), CONF, True))
        self.assertNotIn('00101', text)
        self.assertNotIn('retries', text)


class Cli(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        d = Path(self.dir.name)
        (d / 'run').mkdir()
        (d / 'bin').mkdir()
        self.log = d / 'log'
        for name in ('systemctl', 'pkexec', 'omamobile-sit'):
            fake = d / 'bin' / name
            fake.write_text(f'#!/bin/sh\necho "{name} $*" >> "{self.log}"\n'
                            + ('exit 1\n' if name == 'systemctl' else ''))
            fake.chmod(0o755)
        self.helper = d / 'omamobile-sit-config'
        self.helper.write_text('#!/bin/sh\n')
        self.helper.chmod(0o755)
        (d / 'modem-sit.conf').write_text('[network]\napn = internet.example\n[data]\nroaming = no\n')
        self.switch = d / 'omamobile-modem-switch'
        self.switch.write_text('#!/bin/sh\n[ "$1" = status ] && echo \'{"available": true, "enabled": false, '
                               '"running": false, "started": false, "provisioned": true, "sleep_blocked": false, '
                               '"restart_needed": false}\'\n')
        self.switch.chmod(0o755)
        self.env = dict(os.environ, OMAMOBILE_SIT_RUN=str(d / 'run'), OMAMOBILE_SIT_CONFIG=str(d / 'modem-sit.conf'),
                        OMAMOBILE_SIT_CONFIG_HELPER=str(self.helper), OMAMOBILE_MM='none',
                        OMAMOBILE_MODEM_SWITCH=str(self.switch), PATH=str(d / 'bin'))
        self.d = d

    def tearDown(self):
        self.dir.cleanup()

    def run_tool(self, *args):
        return subprocess.run([sys.executable, str(TOOL), *args], env=self.env, capture_output=True,
                              text=True, timeout=20)

    def test_status(self):
        (self.d / 'run' / 'state.json').write_text(json.dumps(state()))
        v = json.loads(self.run_tool('status').stdout)
        self.assertEqual((v['installed'], v['running'], v['data']['enabled']), (True, True, False))
        self.assertEqual((v['apn']['configured'], v['roaming']['allowed']), ('internet.example', False))
        self.assertEqual((v['modem']['enabled'], v['modem']['provisioned']), (False, True))
        self.switch.unlink()
        self.assertIsNone(json.loads(self.run_tool('status').stdout)['modem'])

    def test_not_installed(self):
        self.helper.unlink()
        v = json.loads(self.run_tool('status').stdout)
        self.assertFalse(v['installed'])

    def test_changes(self):
        if os.geteuid() == 0:
            self.skipTest('runs the helper directly as root')
        self.run_tool('data', 'on')
        self.run_tool('roaming', 'off')
        self.run_tool('apn', 'internet.example')
        self.run_tool('attach-apn', 'ims')
        self.run_tool('modem', 'off')
        self.run_tool('modem', 'on')
        self.assertEqual(self.log.read_text().splitlines(), [
            'omamobile-sit data on',
            f'pkexec {self.helper} set roaming off',
            f'pkexec {self.helper} set apn internet.example',
            f'pkexec {self.helper} set attach_apn ims',
            f'pkexec {self.switch} off',
            f'pkexec {self.switch} on'])
        self.assertEqual(self.run_tool('data', 'maybe').returncode, 2)
        self.assertEqual(self.run_tool('modem', 'restart').returncode, 2)


class DescribeModemManager(unittest.TestCase):
    def test_mm_not_running_still_installed(self):
        v = mn.describe_mm(None, mm_running=False)
        self.assertTrue(v['installed'])
        self.assertFalse(v['running'])
        self.assertIsNone(v['modem'])

    def test_mm_registered_connected_and_roaming(self):
        v = mn.describe_mm(
            dict(State=11, AccessTechnologies=1 << 14, SignalQuality=(72, True),
                 OperatorName='ExampleTel', RegistrationState=1,
                 EnabledFacilityLocks=0, SimPresent=True,
                 BearerConnected=True, BearerApn='internet.example'),
            mm_running=True,
            nm_wwan=True,
        )
        self.assertEqual((v['installed'], v['running'], v['carrier'], v['registration'], v['tech'], v['signal']),
                         (True, True, 'ExampleTel', 'home', 'LTE', 72))
        self.assertEqual(v['sim'], dict(state='ready', pin_lock='off'))
        self.assertEqual(v['data'], dict(enabled=True, up=True, available=True))
        self.assertEqual(v['apn']['in_use'], 'internet.example')
        self.assertEqual((v['voice'], v['sms'], v['modem']), (True, True, None))

        r = mn.describe_mm(
            dict(State=8, AccessTechnologies=1 << 15, SignalQuality=(55, False),
                 OperatorName='RoamTel', RegistrationState=5, SimPresent=True),
            mm_running=True,
        )
        self.assertEqual((r['registration'], r['tech'], r['signal'], r['roaming']['now']),
                         ('roaming', '5G', -1, True))

    def test_mm_sim_absent_and_pin_locked(self):
        absent = mn.describe_mm(dict(State=-1, StateFailedReason=2), mm_running=True)
        self.assertEqual((absent['registration'], absent['sim']['state'], absent['carrier']),
                         ('searching', 'absent', ''))
        pin = mn.describe_mm(dict(State=2, UnlockRequired=2), mm_running=True)
        self.assertEqual((pin['registration'], pin['sim']), ('not-registered', dict(state='pin', pin_lock='on')))
        puk = mn.describe_mm(dict(State=2, UnlockRequired=3), mm_running=True)
        self.assertEqual(puk['sim']['state'], 'puk')
        disabled_no_sim = mn.describe_mm(dict(State=3, SimPresent=False, SignalQuality=(80, True)), mm_running=True)
        self.assertEqual(disabled_no_sim['sim']['state'], 'absent')
        self.assertEqual(disabled_no_sim['signal'], -1)

    def test_mm_nm_gsm_apn_roaming_and_initial_eps(self):
        v = mn.describe_mm(
            dict(
                State=11,
                AccessTechnologies=1 << 15,
                SignalQuality=(82, True),
                OperatorName='ExampleTel',
                RegistrationState=5,
                SimPresent=True,
                BearerConnected=True,
                BearerApn='fast.example',
                InitialEpsApn='ims.example',
                InitialEpsConfiguredApn='ims.example',
            ),
            mm_running=True,
            nm_wwan=True,
            nm_gsm=dict(apn='fast.example', roaming_allowed=False),
        )
        self.assertEqual(v['apn'], dict(
            in_use='fast.example',
            source='manual',
            configured='fast.example',
            attach_in_use='ims.example',
            attach_source='manual',
            attach_configured='ims.example',
        ))
        self.assertEqual(v['roaming'], dict(now=True, allowed=False))
        # RegistrationState 6 (home SMS-only) and 9 (home CSFB-not-preferred) count as home
        for reg_state in (6, 9):
            h = mn.describe_mm(dict(State=8, RegistrationState=reg_state, OperatorName='HomeTel'), mm_running=True)
            self.assertEqual((h['registration'], h['roaming']['now']), ('home', False))


class CliModemManager(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        d = Path(self.dir.name)
        (d / 'bin').mkdir()
        self.log = d / 'log'
        self.state_file = d / 'nm_state'
        self.state_file.write_text('gsm-uuid-1\nauto\nyes\nno\n')
        self.mm_bin = d / 'ModemManager'
        self.mm_bin.write_text('#!/bin/sh\n')
        self.mm_bin.chmod(0o755)
        nmcli = d / 'bin' / 'nmcli'
        nmcli.write_text(f'''#!/usr/bin/env python3
import sys
from pathlib import Path

args = sys.argv[1:]
Path({str(self.log)!r}).open('a').write('nmcli ' + ' '.join(args) + '\\n')
sf = Path({str(self.state_file)!r})
lines = sf.read_text().splitlines() if sf.exists() else []
uuid, apn, auto_cfg, home_only = (lines + ['', '', 'yes', 'no'])[:4]

if args == ['radio', 'wwan']:
    print('enabled')
elif args[:3] == ['-t', '-f', 'UUID,TYPE,ACTIVE'] and args[3:] == ['connection', 'show']:
    if uuid:
        print(f'{{uuid}}:gsm:yes')
elif len(args) >= 6 and args[:3] == ['-t', '-f', 'gsm.apn,gsm.auto-config,gsm.home-only'] and args[3:5] == ['connection', 'show']:
    print(f'gsm.apn:{{apn if apn != "auto" else ""}}')
    print(f'gsm.auto-config:{{auto_cfg}}')
    print(f'gsm.home-only:{{home_only}}')
elif args[:3] == ['connection', 'add', 'type'] and 'gsm' in args:
    uuid = 'gsm-uuid-created'
    sf.write_text(f'{{uuid}}\\n{{apn}}\\n{{auto_cfg}}\\n{{home_only}}\\n')
elif args[:2] == ['connection', 'modify']:
    it = iter(args[3:])
    for k in it:
        v = next(it, '')
        if k == 'gsm.apn':
            apn = v or 'auto'
        elif k == 'gsm.auto-config':
            auto_cfg = v
        elif k == 'gsm.home-only':
            home_only = v
    sf.write_text(f'{{uuid}}\\n{{apn}}\\n{{auto_cfg}}\\n{{home_only}}\\n')
sys.exit(0)
''')
        nmcli.chmod(0o755)
        self.env = dict(
            os.environ,
            OMAMOBILE_SIT_RUN=str(d / 'run'),
            OMAMOBILE_SIT_CONFIG=str(d / 'missing.conf'),
            OMAMOBILE_SIT_CONFIG_HELPER=str(d / 'missing-helper'),
            OMAMOBILE_MODEM_SWITCH=str(d / 'missing-switch'),
            OMAMOBILE_MM_BIN=str(self.mm_bin),
            OMAMOBILE_MM='session',
            PATH=f"{d / 'bin'}:/usr/bin:/bin",
        )
        self.d = d

    def tearDown(self):
        self.dir.cleanup()

    def test_mm_nm_apn_roaming_and_validation(self):
        p = self.run_tool('apn', 'internet.example')
        self.assertEqual(p.returncode, 0, p.stderr)
        p = self.run_tool('roaming', 'off')
        self.assertEqual(p.returncode, 0, p.stderr)
        log_txt = self.log.read_text()
        self.assertIn('nmcli connection modify gsm-uuid-1 gsm.apn internet.example gsm.auto-config no', log_txt)
        self.assertIn('nmcli connection modify gsm-uuid-1 gsm.home-only yes', log_txt)

        # Auto-create GSM connection if none exists yet
        self.state_file.write_text('\nauto\nyes\nno\n')
        p = self.run_tool('apn', 'carrier.example')
        self.assertEqual(p.returncode, 0, p.stderr)
        log_txt = self.log.read_text()
        self.assertIn('nmcli connection add type gsm ifname * con-name Mobile data', log_txt)
        self.assertIn('nmcli connection modify gsm-uuid-created gsm.apn carrier.example gsm.auto-config no', log_txt)

        p = self.run_tool('apn', 'auto')
        self.assertEqual(p.returncode, 0, p.stderr)
        auto_log = self.log.read_text()
        self.assertIn('nmcli connection modify gsm-uuid-created gsm.auto-config yes', auto_log)
        self.assertNotIn('gsm.apn  gsm.auto-config', auto_log)

        self.assertEqual(self.run_tool('apn', 'bad apn').returncode, 2)
        self.assertEqual(self.run_tool('attach-apn', 'bad apn').returncode, 2)
        self.assertEqual(self.run_tool('modem', 'on').returncode, 1)

    def run_tool(self, *args):
        return subprocess.run([sys.executable, str(TOOL), *args], env=self.env, capture_output=True,
                              text=True, timeout=20)

    def test_mm_data_toggle_and_dbus_status(self):
        p = self.run_tool('data', 'on')
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn('nmcli radio wwan on', self.log.read_text())

        fake = r'''
import dbus, dbus.service, dbus.mainloop.glib
from gi.repository import GLib
dbus.mainloop.glib.DBusGMainLoop(set_as_default=True)
MM = "org.freedesktop.ModemManager1"
OM = "org.freedesktop.DBus.ObjectManager"
STATE = {"attach": ""}
class FakeModem(dbus.service.Object):
    @dbus.service.method(MM + ".Modem.Modem3gpp", in_signature="a{sv}")
    def SetInitialEpsBearerSettings(self, settings):
        STATE["attach"] = str(settings.get("apn", ""))
class FakeMM(dbus.service.Object):
    @dbus.service.method(OM, out_signature="a{oa{sa{sv}}}")
    def GetManagedObjects(self):
        return {
            dbus.ObjectPath("/org/freedesktop/ModemManager1/Modem/0"): {
                MM + ".Modem": dbus.Dictionary({
                    "State": dbus.Int32(11),
                    "StateFailedReason": dbus.UInt32(0),
                    "AccessTechnologies": dbus.UInt32(1 << 14),
                    "SignalQuality": dbus.Struct((dbus.UInt32(68), True), signature="ub"),
                    "UnlockRequired": dbus.UInt32(1),
                    "Sim": dbus.ObjectPath("/org/freedesktop/ModemManager1/SIM/0"),
                    "Bearers": dbus.Array([dbus.ObjectPath("/org/freedesktop/ModemManager1/Bearer/0")], signature="o"),
                }, signature="sv"),
                MM + ".Modem.Modem3gpp": dbus.Dictionary({
                    "OperatorName": dbus.String("KodiakTel"),
                    "RegistrationState": dbus.UInt32(1),
                    "EnabledFacilityLocks": dbus.UInt32(0),
                    "InitialEpsBearer": dbus.ObjectPath("/org/freedesktop/ModemManager1/Bearer/1"),
                    "InitialEpsBearerSettings": dbus.Dictionary({"apn": dbus.String(STATE["attach"])}, signature="sv"),
                }, signature="sv"),
            },
            dbus.ObjectPath("/org/freedesktop/ModemManager1/SIM/0"): {
                MM + ".Sim": dbus.Dictionary({"Active": dbus.Boolean(True)}, signature="sv"),
            },
            dbus.ObjectPath("/org/freedesktop/ModemManager1/Bearer/0"): {
                MM + ".Bearer": dbus.Dictionary({
                    "Connected": dbus.Boolean(True),
                    "Properties": dbus.Dictionary({"apn": dbus.String("internet.example")}, signature="sv"),
                }, signature="sv"),
            },
            dbus.ObjectPath("/org/freedesktop/ModemManager1/Bearer/1"): {
                MM + ".Bearer": dbus.Dictionary({
                    "Connected": dbus.Boolean(True),
                    "Properties": dbus.Dictionary({"apn": dbus.String(STATE["attach"] or "ims.default")}, signature="sv"),
                }, signature="sv"),
            },
        }
bus = dbus.SessionBus()
name = dbus.service.BusName(MM, bus)
obj = FakeMM(bus, "/org/freedesktop/ModemManager1")
modem = FakeModem(bus, "/org/freedesktop/ModemManager1/Modem/0")
print("ready", flush=True)
GLib.MainLoop().run()
'''
        runner = r'''
import subprocess, sys
mm = subprocess.Popen([sys.executable, "-c", sys.argv[1]], stdout=subprocess.PIPE, text=True)
try:
    assert mm.stdout.readline().strip() == "ready"
    subprocess.check_call([sys.executable, sys.argv[2], "apn", "internet.example"])
    subprocess.check_call([sys.executable, sys.argv[2], "roaming", "off"])
    subprocess.check_call([sys.executable, sys.argv[2], "attach-apn", "ims.kodiak"])
    out = subprocess.check_output([sys.executable, sys.argv[2], "status"], text=True)
    print(out.strip(), flush=True)
finally:
    mm.terminate()
    mm.wait(timeout=5)
'''
        proc = subprocess.run(
            ['dbus-run-session', '--', sys.executable, '-c', runner, fake, str(TOOL)],
            env=self.env, capture_output=True, text=True, timeout=20,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout.strip())
        self.assertTrue(data['installed'])
        self.assertTrue(data['running'])
        self.assertEqual((data['carrier'], data['registration'], data['tech'], data['signal']),
                         ('KodiakTel', 'home', 'LTE', 68))
        self.assertEqual(data['sim'], dict(state='ready', pin_lock='off'))
        self.assertEqual(data['data'], dict(enabled=True, up=True, available=True))
        self.assertEqual(data['roaming'], dict(now=False, allowed=False))
        self.assertEqual(data['apn'], dict(
            in_use='internet.example',
            source='manual',
            configured='internet.example',
            attach_in_use='ims.kodiak',
            attach_source='manual',
            attach_configured='ims.kodiak',
        ))
        self.assertIsNone(data['modem'])


if __name__ == '__main__':
    unittest.main()
