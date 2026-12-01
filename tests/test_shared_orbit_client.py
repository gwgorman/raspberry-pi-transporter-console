import json,sys,tempfile,time,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from shared_orbits import SharedSatelliteTelemetryService,catalog_condition

class SharedClientTests(unittest.TestCase):
    def test_client_keeps_producer_timestamps_and_cannot_fetch_catalogs(self):
        with tempfile.TemporaryDirectory() as directory:
            client = SharedSatelliteTelemetryService(directory,'http://hub.local:8780/api/space')
            stamp = time.time()-10
            payload = {'source':'household-orbit-hub','updated':stamp,'catalog_updated':stamp-100,
                       'catalog_count':2,'connected':True,'overhead':[{'name':'ISS'}]}
            class Response:
                def __enter__(self):return self
                def __exit__(self,*args):pass
                def read(self,*args):return json.dumps(payload).encode()
            with patch('urllib.request.urlopen',return_value=Response()) as fetch:
                client._poll()
                for _ in range(5):self.assertEqual(client.snapshot()['updated'],stamp)
            self.assertEqual(fetch.call_count,1)
            self.assertEqual(fetch.call_args.args[0].full_url,client.url)
            restarted = SharedSatelliteTelemetryService(directory,client.url)
            self.assertFalse(restarted.snapshot()['connected'])
            self.assertEqual(restarted.snapshot()['overhead'],[])
            self.assertEqual(restarted.snapshot()['updated'],stamp)

    def test_frozen_producer_positions_are_not_presented_as_live(self):
        with tempfile.TemporaryDirectory() as directory:
            client = SharedSatelliteTelemetryService(directory,'http://hub.local:8780/api/space')
            client._accept({'source':'household-orbit-hub','updated':time.time()-120,
                            'connected':True,'catalog_count':2,'overhead':[{'name':'ISS'}]})
            self.assertEqual(catalog_condition(client.snapshot())[0],'fault')
            self.assertEqual(client.snapshot()['overhead'],[])
