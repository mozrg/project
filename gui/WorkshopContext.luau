local Tag = game:GetService("CollectionService")
local Players = game:GetService("Players")
local Context = {}
local selected

function Context.Get()
 if selected and selected.Parent and selected:FindFirstChild("WorkbenchStation") then return selected end
 return workspace:WaitForChild("Workshop")
end

function Context.Resolve(source)
 local node = source
 while node and node ~= workspace do
  if Tag:HasTag(node,"PlayableWorkshop") then return node end
  node = node.Parent
 end
 local player=Players.LocalPlayer
 local root=player and player.Character and player.Character:FindFirstChild("HumanoidRootPart")
 if not root then return Context.Get() end
 local closest, distance = nil, math.huge
 for _,room in Tag:GetTagged("PlayableWorkshop") do
  local station = room:FindFirstChild("WorkbenchStation")
  local point = station and station:FindFirstChild("PromptPart")
  if point then
   local d=(point.Position-root.Position).Magnitude
   if d<distance then closest,distance=room,d end
  end
 end
 return closest or Context.Get()
end

function Context.Select(room)
 selected=room
end
return Context