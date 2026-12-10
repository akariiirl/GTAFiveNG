"""Synthetic BeamNG API checks for the experimental 47-cell stream controller."""
from pathlib import Path
import unittest

from lupa import LuaRuntime


class LosSantosStreamTests(unittest.TestCase):
    def test_road_priority_batched_collision_and_missing_cell_hold(self):
        lua = LuaRuntime()
        lua.globals().stream = lua.execute(
            (Path(__file__).resolve().parents[1] / 'src/lsf_stream.lua').read_text()
        )
        lua.execute('''
        createdOrder, collisionReloads, held = {}, 0, false
        local function spec(name, archetype, collision)
          return {name=name, shapeName='/shapes/'..name..'.dae',
                  sourceArchetype=archetype, collisionType=collision}
        end
        local manifests = {
          ['0_0'] = {spec('bush','prop_bush_01','None'),
                     spec('road','bh1_rd2sect_02_r7_05','None'),
                     spec('physics','collision_source','Collision Mesh')},
          ['0_1'] = {spec('northroad','fwy_01_rd_14','None'),
                     spec('northphysics','collision_source','Collision Mesh')},
          ['1_0'] = {spec('eastroad','kt1_rd_02_r3e','None'),
                     spec('eastphysics','collision_source','Collision Mesh')}
        }
        function jsonReadFile(path)
          if path:find('index.json',1,true) then
            return {cells={'0_0','0_1','1_0'},origin={0,0},spawn_cell='0_0'}
          end
          return manifests[path:match('([^/]+)%.json$')]
        end
        function jsonWriteFile() end
        function getCurrentLevelIdentifier() return 'los_santos_fazes' end
        function createObject()
          return {setField=function() end,
                  registerObject=function(self,name)
                    createdOrder[#createdOrder+1]=name; return true
                  end,
                  delete=function() end}
        end
        FS={fileExists=function() return true end}
        scenetree={findObject=function()
          return {addObject=function() end}
        end}
        vehicle={position={x=0.5,y=0.5,z=1},
                 getPosition=function(self) return self.position end,
                 getVelocity=function() return {x=0,y=0,z=0} end}
        be={reloadCollision=function() collisionReloads=collisionReloads+1 end,
            getPlayerVehicle=function() return vehicle end}
        simTimeAuthority={pushPauseRequest=function() held=true end,
                          popPauseRequest=function() held=false end}
        stream.onExtensionLoaded()
        stream.onUpdate(0.016)
        assert(createdOrder[1]=='physics' and createdOrder[2]=='road'
               and createdOrder[3]=='bush')
        assert(collisionReloads==1 and not held)
        stream.onUpdate(0.016)
        assert(collisionReloads==1) -- first prefetched cell waits for its neighbor
        stream.onUpdate(0.016)
        assert(collisionReloads==2) -- both neighbors become collision-ready together
        local status=stream.status()
        assert(#status.ready_cells==3 and status.pending_collision_cells==0)
        vehicle.position={x=520,y=0.5,z=1}
        stream.onUpdate(0.016)
        status=stream.status()
        assert(held and status.hold_reason=='unconverted_cell'
               and status.blocked_cell=='2_0')
        ''')


if __name__ == '__main__':
    unittest.main()
