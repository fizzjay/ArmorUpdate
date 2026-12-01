"""Refresh/logging scope contracts; no native transport guarantee."""
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]
def source(file):return (ROOT/file).read_text(encoding='utf-8-sig')
class QuietSync(unittest.TestCase):
    def test_refresh_interval_staggered_without_delaying_dirty_sends(self):
        net=source('pchost/Net.cs')
        self.assertIn('30f+((uint)connection.Identifier%11)*.5f',net)
        self.assertIn('if(!full && selected.Count==0) return;',net)
        server=source('pchost/ServerArmor.cs')
        self.assertIn('if(row[slot]<0) {row[8+slot]=0;continue;}',server)
        self.assertIn('ServerArmor._dirty || needsSync',server)
    def test_identical_tables_are_ignored_on_both_clients(self):
        for file in ('quest/Draw.cs','pchost/ClientArmor.cs'):
            text=source(file);start=text.index('internal static void OnTable(')
            block=text[start:text.index('// Token:',start)]
            self.assertIn('previous[i]!=pair.Value[i]',block)
            self.assertLess(block.index('if(same) return;'),block.index('Table.Clear();'))
    def test_diagnostics_exit_before_allocating_details(self):
        for file in ('quest/CosmeticCoverage.cs','pchost/CosmeticCoverage.cs'):
            text=source(file);block=text[text.index('private void Diagnose('):]
            self.assertLess(block.index('if(!Settings.Debug) return;'),block.index('new Dictionary<string, int>()'))
        crafting=source('shared/ArmorCrafting.cs')
        block=crafting[crafting.index('private static void TrackDiagnostic('):]
        self.assertLess(block.index('if(!Settings.Debug) return;'),block.index('Get(__instance,"currentProject")'))
        block=crafting[crafting.index('if(RemovalGrace(project.Station)) { __result=false; return; }'):]
        self.assertLess(block.index('if(!Settings.Debug) return;'),block.index('string logKey='))
