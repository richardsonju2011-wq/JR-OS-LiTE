"""Native encrypted-keyring interaction contracts; runtime proof requires QEMU."""
import json,subprocess,sys,unittest
from pathlib import Path
from unittest.mock import Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'debian'))
from qemu_keyring import create_native_keyring

def widget(name,role='label',password=False):
 return {'name':name,'role':role,'password':password,'enabled':True,'trail':[1],'x':100,'y':200 if name=='Password' else 250}
class KeyringTests(unittest.TestCase):
 def test_real_password_and_confirmation_use_native_focus_and_continue(self):
  pages=iter([[widget('Choose password for new keyring'),widget('Password','password text',True),widget('Confirm','password text',True)],[widget('Continue','button')]])
  calls=[]
  def call(*args,**kwargs):
   calls.append((args,kwargs))
   return subprocess.CompletedProcess(args,0,stdout=json.dumps(next(pages))) if '--keyring-dialog' in args else subprocess.CompletedProcess(args,0,stdout='')
  self.assertTrue(create_native_keyring(call,'test-only-fixture-password'))
  typed=[kw['input'] for args,kw in calls if args[:2]==('xdotool','type')]
  self.assertEqual(typed,['test-only-fixture-password']*2)
  self.assertEqual(sum(args[:2]==('xdotool','mousemove') for args,kw in calls),2)
  self.assertFalse(any('--focus' in args for args,kw in calls))
  self.assertEqual(sum('--activate' in args for args,kw in calls),1)
  self.assertFalse(any('--password-store=basic' in args or '--no-sandbox' in args for args,kw in calls))
 def test_unrelated_or_unknown_dialog_is_not_accepted(self):
  for page in [[],[widget('Unlock keyring')]]:
   call=Mock(return_value=subprocess.CompletedProcess([],0,stdout=json.dumps(page)))
   self.assertFalse(create_native_keyring(call,'nonempty'));self.assertEqual(call.call_count,1)
  with self.assertRaises(ValueError):create_native_keyring(Mock(),'')
 def test_unexpected_creation_fields_fail_closed(self):
  call=Mock(return_value=subprocess.CompletedProcess([],0,stdout=json.dumps([widget('Choose password for new keyring')])))
  with self.assertRaises(RuntimeError):create_native_keyring(call,'nonempty')
 def test_invalid_native_coordinates_rejected_before_input(self):
  for value in [-1,32768,True,'100']:
   fields=[widget('Password','password text',True),widget('Confirm','password text',True)]
   fields[0]['x']=value
   call=Mock(return_value=subprocess.CompletedProcess([],0,stdout=json.dumps([widget('Choose password for new keyring')]+fields)))
   with self.assertRaises(RuntimeError):create_native_keyring(call,'nonempty')
   self.assertEqual(call.call_count,1)
if __name__=='__main__':unittest.main()
