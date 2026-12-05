local Players=game:GetService("Players")
local K=require(script.Parent.UIKit)
local registry=require(game.ReplicatedStorage.Shared.Registry.Tools)
local desk=require(script.Parent.DeskTools)
local assets=game.ReplicatedStorage.Shared.Assets.Tools
local Cart={}
local dialog,request,getState,changed
local signatures=setmetatable({},{__mode="k"})
local function withinReach()
	local char=Players.LocalPlayer.Character
	local root=char and char:FindFirstChild("HumanoidRootPart")
	local part=require(script.Parent.WorkshopContext).Get().GarageRefitCollisions.ToolCart
	return root and (root.Position-part.Position).Magnitude<=10
end
function Cart.Close()
	if dialog then dialog:Destroy();dialog=nil;changed() end
end
function Cart.IsOpen() return dialog~=nil end
function Cart.Sync(st)
	local workshop=require(script.Parent.WorkshopContext).Get()
	local collisions=workshop:FindFirstChild("GarageRefitCollisions")
 local custom=collisions and collisions:FindFirstChild("ToolDeck")
 local refit=workshop:FindFirstChild("GarageRefit")
 local deck=if custom then custom.Value else refit and refit:FindFirstChild("TF_CartRubberTop_Rubber",true)
	if not deck then return end
	local keys={}
	for _,id in registry.Order do if st and (id=="CheapIron" or (st.ownedTools or {})[id]) and id~=st.equippedTool then table.insert(keys,id) end end
	local key=table.concat(keys,"/")
	if key==signatures[workshop] then return end
 signatures[workshop]=key
	local old=workshop:FindFirstChild("StoredEquipment")
	if old then old:Destroy() end
	local stored=Instance.new("Folder");stored.Name="StoredEquipment";stored.Parent=workshop
	for i,id in keys do
		local p=deck.CFrame:PointToWorldSpace(Vector3.new((i-1)*1.15-.65,deck.Size.Y*.5,0))
		local baseName=if id=="CheapIron" then "MainsRest" elseif id=="SolderStation" then "PencilBase" else "AirBase"
		local base=assets[baseName]:Clone();base.Parent=stored;base:PivotTo(CFrame.new(p))
		if id~="CheapIron" then
			p+=Vector3.new(0,0,.56)
			local rest=assets.MainsRest:Clone();rest:PivotTo(CFrame.new(p));rest.Parent=stored
			if id=="HotAirStation" then rest:ScaleTo(1.65) end
		end
		local pen=assets[desk.Handpiece(id)]:Clone();pen:PivotTo(CFrame.new(p+Vector3.new(if id=="HotAirStation" then -.38 else -.28,if id=="HotAirStation" then .14 else .065,0)));pen.Parent=stored
	end
end
function Cart.Init(req,read,onChange)
	request=req;getState=read;changed=onChange
end
function Cart.Open()
	if dialog or not withinReach() or not getState() then return end
	local st=getState()
	local gui=Instance.new("ScreenGui");gui.Name="ToolCabinet";gui.ResetOnSpawn=false;gui.DisplayOrder=55;gui.Parent=Players.LocalPlayer.PlayerGui;dialog=gui
	local pane=K.MakeFrame({Name="Drawers",Size=UDim2.new(.88,0,0,394),Position=UDim2.fromScale(.5,.52),AnchorPoint=Vector2.new(.5,.5),BackgroundColor3=K.Theme.Paper,Stroke=true,StrokeColor=Color3.fromRGB(74,72,67),StrokeThickness=2,Corner=false,Padding=0,Parent=gui})
	local bound=Instance.new("UISizeConstraint");bound.MaxSize=Vector2.new(540,410);bound.Parent=pane
	local hdr=K.MakeFrame({Name="CabinetHeader",Size=UDim2.new(1,0,0,38),BackgroundColor3=K.Theme.Primary,Corner=false,Padding=12,PaddingY=4,Parent=pane})
	K.MakeLabel({Text="ИНСТРУМЕНТАЛЬНАЯ ТУМБА",Font=K.FontBold,TextSize=16,TextColor3=K.Theme.Text,Size=UDim2.new(1,-40,1,0),Parent=hdr})
	K.MakeButton({Name="Close",Text="×",Size=UDim2.fromOffset(28,26),Position=UDim2.new(1,0,0.5,0),AnchorPoint=Vector2.new(1,0.5),BackgroundColor3=K.Theme.Chrome,TextColor3=K.Theme.Ink,StrokeColor=Color3.fromRGB(74,72,67),OnClick=Cart.Close,Parent=hdr})
	local pending=false
	local function addModelThumb(rowParent, modelTmpl)
		local thumb=K.MakeFrame({Name="Thumb",Size=UDim2.fromOffset(50,50),Position=UDim2.fromOffset(8,9),BackgroundColor3=Color3.fromRGB(28,30,34),Stroke=true,StrokeColor=K.Theme.BorderPaper,Corner=false,Parent=rowParent})
		if modelTmpl and modelTmpl:IsA("Model") then
			local vp=Instance.new("ViewportFrame");vp.Size=UDim2.fromScale(1,1);vp.BackgroundTransparency=1;vp.Ambient=Color3.fromRGB(205,208,212);vp.LightDirection=Vector3.new(-1,-1,-0.5);vp.Parent=thumb
			local cp=modelTmpl:Clone();cp:PivotTo(CFrame.identity);cp.Parent=vp
			local cf,sz=cp:GetBoundingBox();local c=Instance.new("Camera");c.FieldOfView=34;c.CFrame=CFrame.lookAt(cf.Position+Vector3.new(1,.8,1).Unit*math.max(sz.Magnitude*1.6,.05),cf.Position);c.Parent=vp;vp.CurrentCamera=c
		else
			K.MakeLabel({Text="IR",Font=K.FontMono,TextSize=15,TextColor3=K.Theme.Amber,TextXAlignment=Enum.TextXAlignment.Center,Size=UDim2.fromScale(1,1),Parent=thumb})
		end
	end
	for i,id in registry.Order do
		local cfg=registry.List[id]
		local row=K.MakeFrame({Name=id,Position=UDim2.new(0,12,0,48+(i-1)*82),Size=UDim2.new(1,-24,0,68),BackgroundColor3=K.Theme.PaperAlt,Stroke=true,StrokeColor=K.Theme.BorderPaper,Corner=false,Parent=pane})
		local owned=id=="CheapIron" or (st.ownedTools or {})[id]
		local active=(st.equippedTool or "CheapIron")==id
		addModelThumb(row, assets:FindFirstChild(desk.Handpiece(id)))
		K.MakeLabel({Text=cfg.Name,Font=K.FontBold,TextSize=15,TextColor3=K.Theme.Ink,TextWrapped=true,Position=UDim2.fromOffset(66,6),Size=UDim2.new(1,-204,0,30),Parent=row})
		K.MakeLabel({Text=if active then "На верстаке" elseif owned then "Хранится в тумбе" else "Цена: $"..cfg.Price,Font=K.FontSans,TextSize=13,TextColor3=if active then K.Theme.GreenDark else K.Theme.InkMuted,Position=UDim2.fromOffset(66,38),Size=UDim2.new(1,-204,0,22),Parent=row})
		K.MakeButton({Name="Equip",Text=if active then "Установлено" elseif owned then "На верстак" else "Купить $"..cfg.Price,Size=UDim2.fromOffset(124,36),Position=UDim2.new(1,-132,.5,-18),BackgroundColor3=if active then K.Theme.Chrome elseif owned then K.Theme.Accent else K.Theme.Primary,TextColor3=if active then K.Theme.InkMuted else K.Theme.Text,StrokeColor=if active then K.Theme.BorderPaper else Color3.fromRGB(74,72,67),Disabled=active,OnClick=function()
			if active or pending or not withinReach() then return end
			pending=true;local res=request("BuyTool",{toolId=id});pending=false
			if dialog~=gui then return end
			if res and res.ok then Cart.Close();Cart.Open()
			elseif res then local label=row:FindFirstChildWhichIsA("TextLabel");if label then label.Text=res.message end end
		end,Parent=row})
	end
	do
		local eqRow=K.MakeFrame({Name="ThermalCam",Position=UDim2.new(0,12,0,48+3*82),Size=UDim2.new(1,-24,0,68),BackgroundColor3=K.Theme.PaperAlt,Stroke=true,StrokeColor=K.Theme.BorderPaper,Corner=false,Parent=pane})
		local hasTherm=st.ownedEquipment and st.ownedEquipment.ThermalCam==true
		addModelThumb(eqRow, assets:FindFirstChild("ThermalCam"))
		K.MakeLabel({Text="Тепловизор FLIR IR-320",Font=K.FontBold,TextSize=15,TextColor3=K.Theme.Ink,TextWrapped=true,Position=UDim2.fromOffset(66,6),Size=UDim2.new(1,-204,0,30),Parent=eqRow})
		K.MakeLabel({Text=if hasTherm then "Установлен на верстаке [T]" else "Цена: $240 · ИК-поиск КЗ",Font=K.FontSans,TextSize=13,TextColor3=if hasTherm then K.Theme.GreenDark else K.Theme.InkMuted,Position=UDim2.fromOffset(66,38),Size=UDim2.new(1,-204,0,22),Parent=eqRow})
		K.MakeButton({Name="BuyThermal",Text=if hasTherm then "Готов [T]" else "Купить $240",Size=UDim2.fromOffset(124,36),Position=UDim2.new(1,-132,.5,-18),BackgroundColor3=if hasTherm then K.Theme.Chrome else K.Theme.Primary,TextColor3=if hasTherm then K.Theme.InkMuted else K.Theme.Text,StrokeColor=if hasTherm then K.Theme.BorderPaper else Color3.fromRGB(74,72,67),Disabled=hasTherm,OnClick=function()
			if hasTherm or pending or not withinReach() then return end
			pending=true;local res=request("BuyEquipment",{equipId="ThermalCam"});pending=false
			if dialog~=gui then return end
			if res and res.ok then Cart.Close();Cart.Open()
			elseif res then local label=eqRow:FindFirstChildWhichIsA("TextLabel");if label then label.Text=res.message end end
		end,Parent=eqRow})
	end
	changed()
	task.spawn(function() while dialog==gui do task.wait(.25);if dialog==gui and not withinReach() then Cart.Close() end end end)
end
return Cart