"""Regression checks for full active-YMAP geography selection."""
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from selected_region import active_ymap_paths, exterior_collision_path, hd_placements, map_may_overlap, overlaps_placement
from validate_surfaces import is_drivable_road,is_road_asset


class ActiveGeographyTests(unittest.TestCase):
    def test_unplaced_interior_collision_is_not_exterior_road_physics(self):
        self.assertFalse(exterior_collision_path('update/x64/dlcpacks/mpchristmas2018/dlc.rpf/x64/levels/gta5/interiors/x18dlc_int_01.rpf/xs_x18_int_01.ybn'))
        self.assertFalse(exterior_collision_path('x64h.rpf/levels/gta5/interiors/v_int_44.rpf/hi@v_michael.ybn'))
        self.assertFalse(exterior_collision_path('x64i.rpf/levels/gta5/_citye/ma@foo.ybn'))
        self.assertTrue(exterior_collision_path('update/x64/levels/gta5/_citye/downtown_01/fwy_01.rpf/fwy_01_4.ybn'))

    def test_all_active_names_including_other_districts(self):
        evidence={'ymap': {'1':'x64/scentral_01/a.ymap',
                           '2':'update/cityw/vinewood/b.ymap',
                           '3':'x64/desert/c.ymap'}}
        self.assertEqual(len(active_ymap_paths(evidence)), 3)
        with self.assertRaisesRegex(ValueError, 'selection is empty'):
            active_ymap_paths({'ymap': {}})

    def test_far_coordinates_and_outside_anchor_are_retained(self):
        root=ET.fromstring('''<CMapData>
          <streamingExtentsMin x="5100" y="-4100"/>
          <streamingExtentsMax x="5600" y="-3700"/>
          <entities><Item><lodLevel>LODTYPES_DEPTH_HD</lodLevel>
          <archetypeName>real_road</archetypeName>
          <position x="5300" y="-3900" z="20"/>
          <rotation x="0" y="0" z="0" w="1"/>
          </Item></entities></CMapData>''')
        box=[5120,-4000,5250,-3800]
        self.assertTrue(map_may_overlap(root,box))
        placements=hd_placements(root,'other_district.ymap')
        self.assertEqual(placements[0]['position'],[5300,-3900,20])
        archetype=ET.fromstring('''<Item><bbMin x="-100" y="-10" z="-1"/>
          <bbMax x="10" y="10" z="1"/></Item>''')
        self.assertTrue(overlaps_placement(ET.fromstring(placements[0]['xml']),archetype,box))

    def test_missing_streaming_extents_cannot_cull_map(self):
        self.assertTrue(map_may_overlap(ET.fromstring('<CMapData/>'),[0,0,256,256]))

    def test_shadow_geometry_is_not_a_drivable_road(self):
        self.assertTrue(is_drivable_road('sc1_rd_r3_12'))
        self.assertFalse(is_drivable_road('sc1_rd_rnd_tun02_shadow'))

    def test_downtown_and_freeway_road_names(self):
        self.assertTrue(is_road_asset('dt1_rd1_r1_02'))
        self.assertTrue(is_drivable_road('dt1_rd1_r1_02'))
        self.assertTrue(is_road_asset('fwy_01_rd_14'))
        self.assertTrue(is_drivable_road('fwy_01_rd_14'))
        self.assertTrue(is_road_asset('kt1_rd_02_r3e'))
        self.assertTrue(is_drivable_road('kt1_rd_02_r3e'))
        self.assertFalse(is_drivable_road('dt1_rd1_r1_ovly_07'))
        self.assertFalse(is_road_asset('prop_sign_road_01a'))

    def test_rockford_hills_road_sections_near_michael_house(self):
        self.assertTrue(is_road_asset('bh1_rd2sect_02_r7_05'))
        self.assertTrue(is_drivable_road('bh1_rd2sect_02_r7_05'))
        self.assertTrue(is_drivable_road('bh1_rdsect_04_r1_02'))
        self.assertFalse(is_drivable_road('bh1_rd2sect_03_r7_05_ovly'))
        self.assertFalse(is_road_asset('bh1_rd2_fur10'))


if __name__=='__main__': unittest.main()
