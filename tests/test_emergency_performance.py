"""Performance scope contracts; runtime profiling still required."""
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]
def source(file):return (ROOT/file).read_text(encoding='utf-8-sig')
class EmergencyPerformance(unittest.TestCase):
    def test_remote_visuals_not_disabled(self):
        self.assertNotIn('Settings.RemoteArmor',source('quest/Draw.cs'))
        self.assertNotIn('remote_armor',source('quest/Settings.cs'))
    def test_stands_disabled_without_deleting_saved_contents(self):
        stand=source('shared/ArmorStand.cs')
        self.assertIn('readonly bool FeatureEnabled = false;',stand)
        self.assertIn('if(!FeatureEnabled) return false;',stand)
        self.assertIn('if(!ArmorStand.FeatureEnabled) return',source('pchost/ArmorCommands.cs'))
        contains=stand[stand.index('internal static bool Contains'):stand.index('internal static bool NearSocket')]
        self.assertNotIn('LiveDocks()',contains)
        self.assertIn('pickup.Dock.transform',contains)
        self.assertNotIn('SceneDestroy',contains)
    def test_loose_pickup_updates_are_budgeted_not_disabled(self):
        text=source('shared/ArmorStats.cs')
        self.assertNotIn('Settings.RemoteArmor',text)
        self.assertIn('processed<8',text)
        self.assertIn('Stopwatch.Frequency/1000',text)
        self.assertIn('RefreshPickup(value==null ? null : value.TryCast<Pickup>())',text)
        self.assertIn('pendingPickups=null;pendingPickupIndex=0;nextTick=0f;',text)
