"""Cotejo literal por offset, incluyendo los registros de revisión central."""
import unittest
from util import load

EXPECTED={'skill.dat':80,'kis.dat':273,'ritem.dat':208,'com.dat':148,'magic.dat':470}

class TestCotejoLiteral(unittest.TestCase):
    def test_pares_por_offset_con_control_central(self):
        source=[]
        reviews={}
        for n in range(1,16):
            source.extend(load(f'corpus/{n:02}/entrada.csv'))
            for row in load(f'corpus/{n:02}/revision.csv'):
                self.assertNotIn(row['grupo_id'],reviews)
                reviews[row['grupo_id']]=row
        source.extend(load('data/preexistentes/509_para_control_central.csv'))
        for row in load('data/preexistentes/509_revision_central.csv'):
            self.assertNotIn(row['grupo_id'],reviews)
            reviews[row['grupo_id']]=row
        for name,count in EXPECTED.items():
            with self.subTest(resource=name):
                tables={}
                for root in ('ISO_START','DLC_00'):
                    rows=[x for x in source if x['recurso']==root+'/'+name]
                    table={x['offset_inicio']:x['grupo_id'] for x in rows}
                    self.assertEqual(len(rows),len(table))
                    tables[root]=table
                iso,jp=tables['ISO_START'],tables['DLC_00']
                common=set(iso)&set(jp)
                self.assertEqual(len(common),count)
                for off in sorted(common,key=int):
                    a,b=reviews[iso[off]],reviews[jp[off]]
                    self.assertEqual(a['estado'],'revisado')
                    self.assertEqual(b['estado'],'revisado')
                    self.assertTrue(a['es_revisado'])
                    self.assertEqual(a['es_revisado'],b['es_revisado'],f'{name}:{off} {iso[off]}/{jp[off]}')

if __name__=='__main__':
    unittest.main()
