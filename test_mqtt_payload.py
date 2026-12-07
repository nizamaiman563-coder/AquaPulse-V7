"""Run after installing requirements: python -m unittest test_mqtt_payload"""
import json, time, unittest
from mqtt_live import decode_message, Subscriber
from telemetry import age_seconds
from collections import deque
from threading import Lock
from types import SimpleNamespace

class TestPayload(unittest.TestCase):
    def sample(self, **changes):
        data = dict(ts_ms=int(time.time()*1000),level=68.1,flow=3.0,volume_l=0.5,
                    state='NORMAL',valve_command='OPEN',normal_pct=50.0,
                    isolation_s=2.0,distance_cm=8.9)
        data.update(changes)
        return json.dumps(data).encode()
    def test_normal(self):
        self.assertEqual(decode_message(self.sample())['level'],68.1)
    def test_null_fault(self):
        self.assertIsNone(decode_message(self.sample(level=None,distance_cm=None,state='SENSOR_FAULT',valve_command='CLOSED'))['level'])
    def test_old_retained(self):
        self.assertGreater(age_seconds(decode_message(self.sample(ts_ms=int(time.time()*1000)-60000))),10)
    def test_bad(self):
        for payload in [self.sample(level=101),self.sample(state='UNKNOWN'),self.sample(ts_ms=True),self.sample(ts_ms=int(time.time()*1000)+60000),b'[]',b'bad']:
            with self.assertRaises((ValueError,TypeError)): decode_message(payload)
    def test_buffer(self):
        s=Subscriber.__new__(Subscriber);s.topic='test';s.rows=deque(maxlen=320);s.lock=Lock();s.status='test';s.connected=True;s.rx_count=0;s.last_rx=None;s.rejected=0
        msg=SimpleNamespace(topic='test',payload=self.sample());s.on_message(None,None,msg);s.on_message(None,None,msg)
        self.assertEqual(len(s.snapshot()[0]),1)
        s.on_message(None,None,SimpleNamespace(topic='wrong',payload=self.sample()));self.assertEqual(len(s.snapshot()[0]),1)
if __name__=='__main__':unittest.main()
