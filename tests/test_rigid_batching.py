"""Authored geometry/grouping checks and source contracts, not a Unity render test."""
from collections import defaultdict
from pathlib import Path
import unittest
from tools.skin_metal import parse,point
ROOT=Path(__file__).resolve().parents[1]
class RigidBatching(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _,cls.meshes,cls.pieces=parse((ROOT/'quest/ArmorRestored.armor.pack').read_bytes())
    def test_major_chests_can_share_bone_material_batches(self):
        expected={'mushroom.chest':(112,8),'wood.chest':(24,5),'hebios.chest':(64,6)}
        for piece in self.pieces:
            if piece['id'] not in expected: continue
            groups=defaultdict(list)
            for part in piece['parts']:
                self.assertFalse(part['skin'])
                mesh=self.meshes[part['mesh']]
                self.assertEqual(1,len(part['mats']))
                self.assertEqual(1,len(mesh['subs']))
                groups[(part['bone'],tuple(part['mats']))].append(part)
            self.assertEqual(expected[piece['id']],(len(piece['parts']),len(groups)))
            for parts in groups.values():
                self.assertLessEqual(sum(len(self.meshes[p['mesh']]['v']) for p in parts),60000)
    def test_reference_combine_preserves_every_triangle_and_local_position(self):
        for piece in self.pieces:
            groups=defaultdict(list)
            for part in piece['parts']:
                mesh=self.meshes[part['mesh']]
                if not part['skin'] and len(part['mats'])==1 and len(mesh['subs'])==1:
                    groups[(part['bone'],tuple(part['mats']))].append(part)
            for parts in groups.values():
                vertices=[];indices=[];expected=[]
                for part in parts:
                    mesh=self.meshes[part['mesh']];offset=len(vertices)
                    transformed=[point(part['local'],v) for v in mesh['v']]
                    vertices.extend(transformed)
                    sub=[i[0] for i in mesh['subs'][0]]
                    indices.extend(i+offset for i in sub)
                    expected.extend(transformed[i] for i in sub)
                self.assertEqual(expected,[vertices[i] for i in indices])
    def test_native_batching_has_exact_material_and_parent_guards(self):
        text=(ROOT/'quest/Draw.cs').read_text(encoding='utf-8-sig')
        for token in ('renderer.transform.parent.Pointer','materials[0].GetInstanceID()',
                      'materials.Length!=1','filter.sharedMesh.subMeshCount!=1',
                      'materials[0].renderQueue>=3000','scale.x*scale.y*scale.z<=0f',
                      'vertices>60000','rigidBatchMeshes.Count>=128',
                      'Matrix4x4.TRS(source.transform.localPosition,source.transform.localRotation,source.transform.localScale)',
                      'combined.CombineMeshes(new Il2CppStructArray<CombineInstance>(inputs),true,true,false)',
                      'rigidBatchMeshes.Clear();','source.enabled=false'):
            self.assertIn(token,text)
        self.assertLess(text.index('ConfigureRenderer(renderer);',text.index('private static void BatchRigid')),
                        text.index('source.enabled=false',text.index('private static void BatchRigid')))
        self.assertNotIn('Settings.RemoteArmor',text)
