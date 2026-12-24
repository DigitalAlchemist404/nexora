"""Solo fixtures propios, ninguna red ni subprocess."""
import hashlib,json,os,tempfile,unittest
from pathlib import Path
from pieza_por_pieza import organizador_final as o, seguridad as s, agrupador as a, vision
class Hardened(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name).resolve();self.src=self.base/'input';self.src.mkdir()
        self.f=self.src/'receta.txt';self.f.write_bytes(b'receta ficticia')
    def plan(self): return o.plan(self.src)
    def test_original_and_copy_hash(self):
        rows,sk,total=self.plan();before=hashlib.sha256(self.f.read_bytes()).hexdigest()
        out=self.base/'out';sim=o.simulate(self.src,'personal',rows)
        summary=o.execute(self.src,out,'personal',rows,sk,total,s.plan_digest(rows,'personal',out))
        self.assertEqual(summary['archivos_copiados'],1)
        self.assertEqual(hashlib.sha256(self.f.read_bytes()).hexdigest(),before)
        self.assertEqual(sim['archivos'][0]['sha256'],before)
        self.assertEqual(hashlib.sha256((out/sim['archivos'][0]['destino']).read_bytes()).hexdigest(),before)
    def test_same_mtime_change(self):
        rows,sk,total=self.plan();old=self.f.stat()
        self.f.write_bytes(b'RECETA FICTICIA');os.utime(self.f,ns=(old.st_atime_ns,old.st_mtime_ns))
        out=self.base/'out'
        with self.assertRaises(ValueError):o.execute(self.src,out,'personal',rows,sk,total)
        self.assertFalse(out.exists())
    def test_plan_changed(self):
        rows,sk,total=self.plan();out=self.base/'out';digest=s.plan_digest(rows,'personal',out)
        rows[0]['grupo']='otro'
        with self.assertRaises(ValueError):o.execute(self.src,out,'personal',rows,sk,total,digest)
    def test_symlink(self):
        (self.src/'link.txt').symlink_to(self.f)
        self.assertEqual(len(self.plan()[0]),1)
    def test_hardlink(self):
        os.link(self.f,self.src/'alias.txt');self.assertEqual(len(self.plan()[0]),0)
    def test_json(self):
        self.assertEqual(s.strict_json('{"x":1}'),{'x':1})
        for x in ['texto {"x":1}','{"x":1,"x":2}','{"x":NaN}','[]']:
            with self.assertRaises(ValueError):s.strict_json(x)
    def test_paths(self):
        for p in ['../a','a/../b','/a','a\\b','a\n']:
            with self.assertRaises(ValueError):s.checked_parts(p)
    def test_group_policy(self):
        self.assertIsNone(a._elegido(99,['Playa']))
        self.assertIsNone(a._elegido(True,['Playa']))
    def test_snapshot(self):
        rows,_,_=self.plan()
        with s.snapshot(self.src,rows[0]) as p:
            self.assertEqual(p.read_bytes(),self.f.read_bytes());self.assertNotEqual(p,self.f)
        self.assertFalse(p.exists())
    def test_invalid_category(self):
        rows,_,_=o.plan(self.src,use_ai=True,classifier=lambda data:(['invalid'],'alta'))
        self.assertEqual(rows[0]['categoria'],'revisar')
    def test_vision_metadata(self):
        from PIL import Image
        from io import BytesIO
        p=self.src/'fixture.jpg';e=Image.Exif();e[270]='GRUPO_PRUEBA_PPP'
        Image.new('RGB',(800,600),'blue').save(p,exif=e)
        result=vision.miniatura(p,'pillow')
        with Image.open(BytesIO(result)) as image:
            self.assertEqual(max(image.size),640);self.assertFalse(image.getexif())
    def test_review_disagreement(self):
        rows,_,_=o.plan(self.src,use_ai=True,classifier=lambda data:('codigo','alta'))
        self.assertEqual(rows[0]['categoria'],'revisar')
if __name__=='__main__':unittest.main()
