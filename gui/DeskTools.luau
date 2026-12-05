local Tools=game.ReplicatedStorage.Shared.Assets.Tools
local Desk={}
local parked=setmetatable({},{__mode="k"})
local sets={CheapIron={"MainsIron","MainsRest"}, SolderStation={"StationPencil","PencilBase"}, HotAirStation={"AirHandpiece","AirBase"}}
function Desk.Handpiece(id)
	return (sets[id] or sets.CheapIron)[1]
end
function Desk.Equip(id)
	local station=require(script.Parent.WorkshopContext).Get().WorkbenchStation
	local layout=sets[id] or sets.CheapIron
	local old=station:FindFirstChild("FittedToolSet")
	if old and old:GetAttribute("Handpiece")==layout[1] then return old end
	if parked[station] and id=="CheapIron" then
  if old then old:Destroy() end
  local built=parked[station];parked[station]=nil;built.Parent=station;return built
 end
 local model=Instance.new("Model");model.Name="FittedToolSet";model:SetAttribute("Handpiece",layout[1])
	local mount=if station:FindFirstChild("ToolMount") then station.ToolMount.CFrame else CFrame.new(1.84,3.76575,-11.5)
	local base=Tools[layout[2]]:Clone();base.Parent=model;base:PivotTo(mount)
	local rest=base
	if layout[2]~="MainsRest" then
		rest=Tools.MainsRest:Clone();rest.Parent=model;rest:PivotTo(mount*CFrame.new(.55,0,0))
		if id=="HotAirStation" then rest:ScaleTo(1.65) end
		local screen=base.Display
		local template=station:FindFirstChild("StationLCDTemplate")
  local lcd=(if template then template.Value else station.SolderStationMesh:FindFirstChild("StationLCD",true)):Clone()
		lcd.Face=Enum.NormalId.Front;lcd.Enabled=true;lcd.Adornee=screen;lcd.Parent=screen
	end
	local pen=Tools[layout[1]]:Clone();pen.Name="DockedHandpiece";pen.Parent=model
	local radius=if id=="HotAirStation" then .14 else .065
	pen:PivotTo(rest:GetPivot()*CFrame.new(if id=="HotAirStation" then -.38 else -.28,radius,0))
	if old and old:GetAttribute("BuiltIn") then parked[station]=old;old.Parent=nil elseif old then old:Destroy() end
	model.Parent=station
	return model
end
return Desk