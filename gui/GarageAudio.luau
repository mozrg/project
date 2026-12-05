local ContentProvider=game:GetService("ContentProvider")
local TweenService=game:GetService("TweenService")
local Tags=game:GetService("CollectionService")
local Settings=require(script.Parent.GameSettings)
local Context=require(script.Parent.WorkshopContext)
local Audio={}
local sources={}
local active=false
local hot=false

local function volume(s)
 local scale=tonumber(Settings.Get(if s.kind=="solder" then "sfxVolume" else "ambientVolume")) or 1
 return s.gain*scale*(if s.kind=="solder" and hot then 1.35 else 1)
end
local function fade(s,on)
 if not s or s.on==on then return end
 s.on=on
 if s.tween then s.tween:Cancel() end
 if on and not s.sound.IsPlaying then s.sound:Play() end
 local t=TweenService:Create(s.sound,TweenInfo.new(if s.kind=="solder" then .08 elseif on then .60 else .32),{Volume=if on then volume(s) else 0})
 s.tween=t
 t.Completed:Once(function() if s.tween==t then s.tween=nil;if not s.on then s.sound:Stop() end end end)
 t:Play()
end
local function source(p,name,kind,id,gain,near,far,pos)
 local a=p:FindFirstChild(name)
 if not a then a=Instance.new("Attachment");a.Name=name;a.Parent=p end
 if pos then a.WorldPosition=pos end
 local sound=a:FindFirstChildWhichIsA("Sound") or Instance.new("Sound")
 sound.Name=name;sound.SoundId="rbxassetid://"..id;sound.Volume=0;sound.Looped=true
 sound.RollOffMode=Enum.RollOffMode.InverseTapered;sound.RollOffMinDistance=near;sound.RollOffMaxDistance=far;sound.Parent=a
 return {sound=sound,a=a,kind=kind,gain=gain,on=false}
end
local initializing={}
local function register(room)
 if sources[room] or initializing[room] then return end
 initializing[room]=true
 local eq=room:FindFirstChild("Equipment")
 local vent,pc,iron
 if eq then vent=eq.ExtractionFan.Value;pc=eq.ComputerCase.Value;iron=eq.SolderMount.Value
 else
  local refit=room:WaitForChild("GarageRefit",15)
  local node=refit and refit:WaitForChild("TF_HVACTrunk_Zinc_Node",10)
  vent=node and node:WaitForChild("TF_HVACTrunk_Zinc",10);pc=vent;iron=vent
 end
 initializing[room]=nil
 if not vent or not vent.Parent or not pc or not iron or not room.Parent then return end
 local s={}
 s.vent=source(vent,"VentLoop","vent","93422181860849",.15,4.5,27,if eq then nil else Vector3.new(11.48,8.39,-12.14))
 s.pc=source(pc,"ComputerLoop","pc","124841489735435",.11,2.4,9,if eq then nil else Vector3.new(-11.60,4.45,-5.52))
 s.solder=source(iron,"SolderLoop","solder","81761161833727",.085,2.5,7,if eq then nil else Vector3.new(.65,3.5,-10.2))
 sources[room]=s
 fade(s.vent,active)
 task.spawn(function() pcall(function() ContentProvider:PreloadAsync({s.vent.sound,s.pc.sound,s.solder.sound}) end) end)
end
local function current()
 local room=Context.Get()
 if not sources[room] then register(room) end
 return sources[room]
end
function Audio.SetWorkshopActive(v)
 active=v
 for _,s in pairs(sources) do
  fade(s.vent,v);fade(s.pc,v and s.powered==true);if not v then s.powered=false;fade(s.pc,false);fade(s.solder,false) end
 end
end
function Audio.SetComputerPowered(v)
 local s=current();if s then s.powered=v;fade(s.pc,v and active) end
end
function Audio.IsComputerPowered(room)
 local s=sources[room or Context.Get()];return s~=nil and s.powered==true
end
function Audio.SetSoldering(position,hotAir)
 local s=current();if not s then return end;hot=hotAir==true
 s.solder.sound.PlaybackSpeed=if hot then .58 else 1
 if position then s.solder.a.WorldPosition=position end
 fade(s.solder,position~=nil and active)
end
Settings.OnChanged(function()
 for _,s in pairs(sources) do for _,src in {s.vent,s.pc,s.solder} do if src.on then if src.tween then src.tween:Cancel();src.tween=nil end;src.sound.Volume=volume(src) end end end
end)
Tags:GetInstanceAddedSignal("PlayableWorkshop"):Connect(function(r) task.defer(register,r) end)
Tags:GetInstanceRemovedSignal("PlayableWorkshop"):Connect(function(r) sources[r]=nil end)
for _,r in Tags:GetTagged("PlayableWorkshop") do task.defer(register,r) end
return Audio