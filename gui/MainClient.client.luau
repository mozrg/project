local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

-- Disable default PlayerList on [Tab] so Tab cleanly stands up / exits stations
task.spawn(function()
	for _ = 1, 5 do
		local ok = pcall(function()
			StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, false)
		end)
		if ok then break end
		task.wait(0.2)
	end
end)

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Net = require(Shared:WaitForChild("Net"))
local Components = require(Shared:WaitForChild("Registry"):WaitForChild("Components"))

local ClientFolder = script.Parent
local UIKit = require(ClientFolder:WaitForChild("UIKit"))
local SoundFX = require(ClientFolder:WaitForChild("SoundFX"))
local MainMenu = require(ClientFolder:WaitForChild("MainMenu"))
local ComputerOS = require(ClientFolder:WaitForChild("ComputerOS"))
local Workbench3D = require(ClientFolder:WaitForChild("Workbench3D"))
local FirstOrderGuide = require(ClientFolder:WaitForChild("FirstOrderGuide"))
local WorkshopMotion = require(ClientFolder:WaitForChild("WorkshopMotion"))
local Cabinet=require(ClientFolder.ToolCabinet)
local GarageAudio = require(ClientFolder:WaitForChild("GarageAudio"))
local AdminPanel = require(ClientFolder:WaitForChild("AdminPanel"))
task.spawn(WorkshopMotion.Start)

local LocalPlayer = Players.LocalPlayer
local PlayerGui = LocalPlayer:WaitForChild("PlayerGui")

local RequestRemote, PushEvent = Net.GetClient()

local currentState: { [string]: any }? = nil
local serverTimeOffset = 0
local compactStats = false
local seenNotifIds: { [string]: boolean } = {}

-- Create root ScreenGui (IgnoreGuiInset = false so TopBar never collides with Roblox's topbar!)
local screenGui = Instance.new("ScreenGui")
screenGui.Name = "HardwareFactoryHUD"
screenGui.ResetOnSpawn = false
screenGui.IgnoreGuiInset = false
screenGui.Enabled = false
screenGui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
screenGui.Parent = PlayerGui

-- Top HUD Status Bar
local topBar = UIKit.MakeFrame({
	Name = "TopBar",
	Size = UDim2.new(0.96, 0, 0, 48),
	Position = UDim2.new(0.5, 0, 0, 6),
	AnchorPoint = Vector2.new(0.5, 0),
	BackgroundColor3 = UIKit.Theme.Bg,
	BackgroundTransparency = 1,
	Stroke = false,
	Corner = false,
	Padding = 6,
	ZIndex = 15,
	Parent = screenGui,
})


local leftGroup = UIKit.MakeFrame({
	Name = "LeftStats",
	Size = UDim2.fromOffset(0, 34),
	AutomaticSize = Enum.AutomaticSize.X,
	BackgroundColor3 = UIKit.Theme.Bg,
	BackgroundTransparency = 0,
	Stroke = true,
	StrokeColor = UIKit.Theme.Border,
	StrokeThickness = 2,
	Corner = false,
	Parent = topBar,
})
UIKit.MakeList(leftGroup, 0, Enum.FillDirection.Horizontal).VerticalAlignment = Enum.VerticalAlignment.Center

local cashLabel = UIKit.MakeLabel({
	Name = "Cash",
	Text = "$0",
	Size = UDim2.fromOffset(0, 32),
	AutomaticSize = Enum.AutomaticSize.X,
	BackgroundTransparency = 1,
	TextColor3 = UIKit.Theme.Green,
	Font = UIKit.FontMono,
	TextSize = 15,
	TextWrapped = false,
	LayoutOrder = 1,
	Parent = leftGroup,
})
UIKit.AddPadding(cashLabel, 10, 4)

UIKit.MakeFrame({ Name = "Sep1", Size = UDim2.fromOffset(1, 22), BackgroundColor3 = UIKit.Theme.Border, Corner = false, LayoutOrder = 2, Parent = leftGroup })

local ratingLabel = UIKit.MakeLabel({
	Name = "Rating",
	Text = "3.8 ★",
	Size = UDim2.fromOffset(0, 32),
	AutomaticSize = Enum.AutomaticSize.X,
	BackgroundTransparency = 1,
	TextColor3 = UIKit.Theme.Amber,
	Font = UIKit.FontMono,
	TextSize = 14,
	TextWrapped = false,
	LayoutOrder = 3,
	Parent = leftGroup,
})
UIKit.AddPadding(ratingLabel, 10, 4)

UIKit.MakeFrame({ Name = "Sep2", Size = UDim2.fromOffset(1, 22), BackgroundColor3 = UIKit.Theme.Border, Corner = false, LayoutOrder = 4, Parent = leftGroup })

local powerLabel = UIKit.MakeLabel({
	Name = "Power",
	Text = "4.0 кВт",
	Size = UDim2.fromOffset(0, 32),
	AutomaticSize = Enum.AutomaticSize.X,
	BackgroundTransparency = 1,
	TextColor3 = UIKit.Theme.Cyan,
	Font = UIKit.FontMono,
	TextSize = 14,
	TextWrapped = false,
	LayoutOrder = 5,
	Parent = leftGroup,
})
UIKit.AddPadding(powerLabel, 10, 4)

local rentAlertLabel = UIKit.MakeLabel({
	Name = "RentAlert",
	Text = "",
	Size = UDim2.fromOffset(0, 32),
	AutomaticSize = Enum.AutomaticSize.X,
	BackgroundTransparency = 0,
	BackgroundColor3 = UIKit.Theme.RedDark,
	TextColor3 = UIKit.Theme.Text,
	Font = UIKit.FontBold,
	TextSize = 13,
	TextWrapped = false,
	LayoutOrder = 8,
	Parent = leftGroup,
})
UIKit.AddPadding(rentAlertLabel, 8, 4)
rentAlertLabel.Visible = false

UIKit.MakeFrame({ Name = "Sep3", Size = UDim2.fromOffset(1, 22), BackgroundColor3 = UIKit.Theme.Border, Corner = false, LayoutOrder = 6, Parent = leftGroup })

local stockLabel = UIKit.MakeLabel({
	Name = "StockBadge",
	Text = "Склад 0",
	Size = UDim2.fromOffset(0, 32),
	AutomaticSize = Enum.AutomaticSize.X,
	BackgroundTransparency = 1,
	TextColor3 = UIKit.Theme.Text,
	Font = UIKit.FontMono,
	TextSize = 13,
	TextWrapped = false,
	LayoutOrder = 7,
	Parent = leftGroup,
})
UIKit.AddPadding(stockLabel, 10, 4)

local centerGroup = UIKit.MakeFrame({
	Name = "CenterTicker",
	Size = UDim2.new(0.32, 0, 1, 0),
	Position = UDim2.fromScale(0.40, 0),
	BackgroundColor3 = UIKit.Theme.Bg,
	BackgroundTransparency = 0,
	Stroke = true,
	StrokeColor = UIKit.Theme.Border,
	StrokeThickness = 2,
	Corner = false,
	Parent = topBar,
})
local orderTicker = UIKit.MakeLabel({
	Name = "OrderTicker",
	Text = "Подойдите к ПК [E] для приёма заказа",
	Size = UDim2.new(1, 0, 0, 18),
	TextSize = 12,
	Font = UIKit.FontBold,
	TextXAlignment = Enum.TextXAlignment.Center,
	TextWrapped = false,
	Parent = centerGroup,
})
local newsTicker = UIKit.MakeLabel({
	Name = "NewsTicker",
	Text = "Рынок: Спокойный рынок",
	Size = UDim2.new(1, 0, 0, 16),
	Position = UDim2.fromOffset(0, 16),
	TextSize = 11,
	TextColor3 = UIKit.Theme.Muted,
	TextXAlignment = Enum.TextXAlignment.Center,
	TextWrapped = false,
	Parent = centerGroup,
})

local rightGroup = UIKit.MakeFrame({
	Name = "QuickStationButtons",
	Size = UDim2.new(0.28, 0, 1, 0),
	Position = UDim2.fromScale(1, 0),
	AnchorPoint = Vector2.new(1, 0),
	BackgroundTransparency = 1,
	Corner = false,
	Parent = topBar,
})
local rLayout = UIKit.MakeList(rightGroup, 5, Enum.FillDirection.Horizontal)
rLayout.VerticalAlignment = Enum.VerticalAlignment.Center
rLayout.HorizontalAlignment = Enum.HorizontalAlignment.Right

-- Dedicated Topmost Toast Container
local toastGui = Instance.new("ScreenGui")
toastGui.Name = "HardwareFactoryToasts"
toastGui.ResetOnSpawn = false
toastGui.IgnoreGuiInset = false
toastGui.DisplayOrder = 80
toastGui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
toastGui.Parent = PlayerGui

local toastContainer = UIKit.MakeFrame({
	Name = "Toasts",
	Size = UDim2.fromOffset(360, 180),
	Position = UDim2.new(0.5, 0, 0, 54),
	AnchorPoint = Vector2.new(0.5, 0),
	BackgroundTransparency = 1,
	Corner = false,
	ZIndex = 40,
	Parent = toastGui,
})
toastContainer.Active = false
local tLayout = UIKit.MakeList(toastContainer, 5)
tLayout.HorizontalAlignment = Enum.HorizontalAlignment.Center
local layoutToasts: () -> ()

local function pushToast(message: string, accentColor: Color3?)
	if layoutToasts then
		layoutToasts()
	end
	local existing = toastContainer:GetChildren()
	local count = 0
	for _, ch in ipairs(existing) do
		if ch:IsA("Frame") then
			count += 1
		end
	end
	if count >= 2 then
		for _, ch in ipairs(existing) do
			if ch:IsA("Frame") then
				ch:Destroy()
				break
			end
		end
	end

	local toast = UIKit.MakeFrame({
		Name = "Toast",
		Size = UDim2.fromOffset(0, 28),
		AutomaticSize = Enum.AutomaticSize.X,
		BackgroundColor3 = UIKit.Theme.Bg,
		BackgroundTransparency = 0,
		Stroke = true,
		StrokeColor = accentColor or UIKit.Theme.BorderBright,
		StrokeThickness = 1,
		Corner = false,
		Padding = 10,
		PaddingY = 4,
		ZIndex = 41,
		Parent = toastContainer,
	})
	toast.Active = false
	local toastConstraint = Instance.new("UISizeConstraint")
	toastConstraint.MaxSize = Vector2.new(420, 32)
	toastConstraint.Parent = toast

	local toastLbl = UIKit.MakeLabel({
		Text = message,
		Size = UDim2.fromOffset(0, 18),
		AutomaticSize = Enum.AutomaticSize.X,
		TextSize = 12,
		Font = UIKit.FontBold,
		TextWrapped = false,
		TextXAlignment = Enum.TextXAlignment.Center,
		TextColor3 = accentColor or UIKit.Theme.Text,
		ZIndex = 42,
		Parent = toast,
	})
	toastLbl.Active = false
	toastLbl.TextTruncate = Enum.TextTruncate.AtEnd
	local lblConstraint = Instance.new("UISizeConstraint")
	lblConstraint.MaxSize = Vector2.new(400, 20)
	lblConstraint.Parent = toastLbl

	local isWarn = (accentColor == UIKit.Theme.Red or accentColor == UIKit.Theme.Amber)
	task.delay(if isWarn then 3.5 else 2.4, function()
		if toast and toast.Parent then
			TweenService:Create(toast, TweenInfo.new(0.22), { BackgroundTransparency = 1 }):Play()
			task.delay(0.24, function()
				if toast and toast.Parent then
					toast:Destroy()
				end
			end)
		end
	end)
end

local sendRequest: (string, { [string]: any }?) -> { [string]: any }
local applyState: ({ [string]: any }) -> ()
local guide
local benchButton

layoutToasts = function()
	local width = screenGui.AbsoluteSize.X
	if width <= 0 then return end
	local atBench = Workbench3D and Workbench3D.IsOpen()
	local osOpen = ComputerOS and ComputerOS.IsOpen()
	local thermalHud = screenGui:FindFirstChild("ThermalHUD", true)
	local thermalOn = thermalHud ~= nil and thermalHud:IsA("GuiObject") and thermalHud.Visible
	local stacked = width < 980
	local topY = if thermalOn then 122 elseif stacked then 92 else 54
	if atBench then
		local oscOn = width >= 760
		local rightSafe = if oscOn then 278 else 16
		local guidePanel = guide and guide.panel
		local guideOn = guidePanel ~= nil and guidePanel.Visible
		local leftSafe = if guideOn then 352 elseif currentState and currentState.activeBoard and currentState.activeBoard.repairOrderId then 176 else 16
		local availW = width - rightSafe - leftSafe
		if availW >= 240 then
			local boxW = math.min(400, availW - 16)
			local centerX = leftSafe + availW * 0.5
			toastContainer.Size = UDim2.fromOffset(boxW, 100)
			toastContainer.AnchorPoint = Vector2.new(0.5, 0)
			tLayout.HorizontalAlignment = Enum.HorizontalAlignment.Center
			toastContainer.Position = UDim2.new(0, math.round(centerX), 0, topY)
		else
			local maxW = math.max(200, width - rightSafe - 24)
			toastContainer.Size = UDim2.fromOffset(maxW, 100)
			toastContainer.AnchorPoint = Vector2.new(0, 0)
			tLayout.HorizontalAlignment = Enum.HorizontalAlignment.Left
			toastContainer.Position = UDim2.new(0, 12, 0, if guideOn then topY + 138 else topY)
		end
	elseif osOpen then
		toastContainer.Size = UDim2.fromOffset(math.min(380, width - 32), 100)
		toastContainer.AnchorPoint = Vector2.new(1, 0)
		tLayout.HorizontalAlignment = Enum.HorizontalAlignment.Right
		toastContainer.Position = UDim2.new(1, -16, 0, 52)
	else
		toastContainer.Size = UDim2.fromOffset(math.min(400, width - 32), 100)
		toastContainer.AnchorPoint = Vector2.new(1, 0)
		tLayout.HorizontalAlignment = Enum.HorizontalAlignment.Right
		toastContainer.Position = UDim2.new(1, -16, 0, if stacked then 92 else 56)
	end
end

local function syncPromptsAndModal()
	local osOpen = ComputerOS.IsOpen()
	local blocked = MainMenu.IsOpen() or osOpen or Workbench3D.IsOpen() or Cabinet.IsOpen()
	ProximityPromptService.Enabled = not blocked
	GuiService.TouchControlsEnabled = not blocked
	local atBench = Workbench3D.IsOpen()
	topBar.Visible = not osOpen
	if benchButton then benchButton.Text=if atBench then "Встать" else "Верстак" end
	layoutToasts()
	if guide then guide:Update(currentState, atBench, osOpen) end
end

local workshopContext=require(script.Parent.WorkshopContext)
local function chooseWorkshop(source)
 if Workbench3D.IsOpen() or ComputerOS.IsOpen() or Cabinet.IsOpen() then return end
 local nextRoom=workshopContext.Resolve(source)
 if nextRoom~=workshopContext.Get() then
  ComputerOS.ResetPower()
  workshopContext.Select(nextRoom)
  if currentState then require(script.Parent.DeskTools).Equip(currentState.equippedTool or "CheapIron");Cabinet.Sync(currentState) end
 end
end
local function reserveChair(kind)
 local room=workshopContext.Get()
 if not room:FindFirstChild("Equipment") then return true end
 local ok=game.ReplicatedStorage:WaitForChild("WorkshopSeating"):InvokeServer(room,kind)
 if not ok then pushToast("Рабочее место занято или находится слишком далеко.",UIKit.Theme.Amber) end
 return ok
end
local function updateWorldScreens()
	local st = currentState
	if not st then
		return
	end
	local ws = workshopContext.Get()
	if not ws then
		return
	end

	-- 1. OrderPC Dual Monitor Live Displays
	local orderPC = ws:FindFirstChild("OrderPC")
	if orderPC then
		local mainPlate = orderPC:FindFirstChild("PCMainScreenPlate")
		local mainGui = mainPlate and mainPlate:FindFirstChild("PCMainScreenGui")
		local mFrame = mainGui and mainGui:FindFirstChildOfClass("Frame")
		if mFrame then
			local clk = mFrame:FindFirstChild("ClockText", true)
			local cashL = mFrame:FindFirstChild("CashText", true)
			local repL = mFrame:FindFirstChild("RatingText", true)
			local ordL = mFrame:FindFirstChild("OrderText", true)
			local newsL = mFrame:FindFirstChild("NewsText", true)
			if clk and clk:IsA("TextLabel") then
				clk.Text = os.date("%H:%M:%S")
			end
			if cashL and cashL:IsA("TextLabel") then
				cashL.Text = UIKit.FormatMoney(st.cash)
			end
			if repL and repL:IsA("TextLabel") then
				repL.Text = string.format("★ %.2f • %d постоянных", st.rating or 0, st.loyalCount or 0)
			end
			if ordL and ordL:IsA("TextLabel") then
				if st.activeOrder then
					local ao = st.activeOrder
					local leftSec = math.max(0, (ao.deadlineAt or 0) - (os.time() + serverTimeOffset))
					ordL.Text = string.format("%s (%s) • %02d:%02d", ao.clientName or "?", UIKit.FormatMoney(ao.reward), math.floor(leftSec / 60), leftSec % 60)
					ordL.TextColor3 = if leftSec < 30 then UIKit.Theme.Red else UIKit.Theme.Green
				else
					ordL.Text = "Нет активного заказа • [E] открыть Биржу"
					ordL.TextColor3 = UIKit.Theme.Text
				end
			end
			if newsL and newsL:IsA("TextLabel") and st.market then
				newsL.Text = string.format("%s • Заказы x%.2f", st.market.EventTitle or "", st.market.OrderPayoutMult or 1.0)
			end
		end

		local sidePlate = orderPC:FindFirstChild("PCSideScreenPlate")
		local sideGui = sidePlate and sidePlate:FindFirstChild("PCSideScreenGui")
		local sFrame = sideGui and sideGui:FindFirstChildOfClass("Frame")
		if sFrame then
			local tickL = sFrame:FindFirstChild("TickerText", true)
			local pwrL = sFrame:FindFirstChild("PowerText", true)
			if tickL and tickL:IsA("TextLabel") and st.market and st.market.Parts then
				local shortMap = {
					Battery18650 = "18650",
					ControllerIC = "BMS",
					Capacitor = "Конд.",
					USBC = "USB-C",
					ToroidCoil = "Дросс.",
					MosfetTO220 = "MOSFET",
					AudioJack35 = "Aud3.5",
					PCB_Powerbank = "PCB",
					PCB_AudioAmp = "PCB Amp",
					PCB_MiniUPS = "PCB UPS",
				}
				local lines = {}
				for _, id in ipairs(Components.Order) do
					local mp = st.market.Parts[id]
					if mp then
						local label = shortMap[id] or id
						table.insert(lines, string.format("%-6s $%-2d (%d)", label, mp.ShopPrice or 0, mp.Stock or 0))
					end
				end
				tickL.Text = table.concat(lines, "\n")
			end
			if pwrL and pwrL:IsA("TextLabel") then
				pwrL.Text = string.format("Щиток: %.1f кВт", st.powerLimitKw or 4.0)
			end
		end
	end

	-- 2. Garage Breaker Panel Live kW Display
	local breaker = ws:FindFirstChild("BreakerPanel")
	local brPlate = breaker and breaker:FindFirstChild("BreakerScreenPlate")
	local brGui = brPlate and brPlate:FindFirstChild("BreakerGui")
	local kwTxt = brGui and brGui:FindFirstChild("KwText", true)
	if kwTxt and kwTxt:IsA("TextLabel") then
		kwTxt.Text = string.format("⚡ %.1f кВт", st.powerLimitKw or 4.0)
	end
end

local function updateTopHUD()
	local st = currentState
	if not st then
		return
	end
	cashLabel.Text = UIKit.FormatMoney(st.cash)
	ratingLabel.Text = string.format("%.2f ★", st.rating or 0)
	powerLabel.Text = string.format("%.1f кВт", st.powerLimitKw or 4.0)

	local devCount = #(st.finishedDevices or {})
	stockLabel.Text = string.format("Склад %d", devCount)
	stockLabel.TextColor3 = UIKit.Theme.Text

	if not compactStats and (st.rentDue or 0) > 0 then
		rentAlertLabel.Visible = true
		rentAlertLabel.Text = string.format("ДОЛГ: %s", UIKit.FormatMoney(st.rentDue))
	else
		rentAlertLabel.Visible = false
	end

	newsTicker.Visible = st.firstOrder ~= "active"
	local boardTestedReady = st.activeOrder and FirstOrderGuide.IsReady(st, st.activeOrder.boardId)
	if st.pendingComplaint then
		orderTicker.Text = "ПРЕТЕНЗИЯ КЛИЕНТА | откройте «Почта» на ПК"
		orderTicker.TextColor3 = UIKit.Theme.Red
	elseif st.activeOrder then
		local ao = st.activeOrder
		local seconds=(ao.deadlineAt or 0)-(os.time()+serverTimeOffset)
		local category=if ao.isTutorial then "Обучение" elseif ao.kind=="Repair" then "Ремонт" else "Сборка"
		orderTicker.Text=category.."  ·  "..(ao.clientName or "Заказ").."  ·  "..UIKit.FormatMoney(ao.reward)
		orderTicker.TextColor3=UIKit.Theme.Text
		local clockText=string.format("%02d:%02d",math.floor(math.abs(seconds)/60),math.abs(seconds)%60)
		newsTicker.Text=if ao.isTutorial then "Без срока" elseif seconds<=0 then "Просрочен на "..clockText else "Осталось "..clockText
		newsTicker.TextColor3=if not ao.isTutorial and seconds<=0 then UIKit.Theme.Red elseif not ao.isTutorial and seconds<30 then UIKit.Theme.Amber else UIKit.Theme.Muted
		if boardTestedReady then newsTicker.Text="Готов к сдаче  ·  "..newsTicker.Text end
	elseif st.firstOrder == "active" then
		orderTicker.Text = "Первый заказ ждёт на ПК"
		orderTicker.TextColor3 = UIKit.Theme.Amber
	elseif devCount > 0 then
		orderTicker.Text = string.format("На складе %d устр. | продайте на «Барахолке»", devCount)
		orderTicker.TextColor3 = UIKit.Theme.Green
	elseif st.activeBoard then
		orderTicker.Text = "Плата на верстаке | соберите, пропаяйте и сделайте Тест ЛБП [7]"
		orderTicker.TextColor3 = UIKit.Theme.Cyan
	else
		orderTicker.Text = "Возьмите заказ на ПК или купите детали в «Магазине»"
		orderTicker.TextColor3 = UIKit.Theme.Muted
	end

	if st.market and not st.activeOrder then
		local mult = st.market.OrderPayoutMult or 1.0
		newsTicker.Text = string.format("Рынок: %s (заказы x%.2f)", st.market.EventTitle or "", mult)
		newsTicker.TextColor3 = if mult > 1.05 then UIKit.Theme.Amber else UIKit.Theme.Muted
	end
end

local function enterMenu(summary: { [string]: any }?, screenName: string?)
	Cabinet.Close();Cabinet.Sync(nil)
	if ComputerOS.IsOpen() then ComputerOS.Close() end
	if Workbench3D.IsOpen() then Workbench3D.Close() end
	Workbench3D.ResetZoom()
	currentState = nil
	WorkshopMotion.SetState(nil)
	GarageAudio.SetWorkshopActive(false)
	screenGui.Enabled = false
	ComputerOS.ResetPower()
	MainMenu.Open(summary, screenName or "Title")
	syncPromptsAndModal()
end

applyState = function(newState: { [string]: any })
	if type(newState) ~= "table" then
		return
	end
	if newState.isAdmin ~= nil then
		AdminPanel.SetAdmin(newState.isAdmin == true)
	elseif newState.menu and newState.menu.isAdmin ~= nil then
		AdminPanel.SetAdmin(newState.menu.isAdmin == true)
	end
	if newState.announcement and type(newState.announcement) == "table" then
		local ann = newState.announcement
		SoundFX.Beep(true)
		pushToast(string.format("ОБЪЯВЛЕНИЕ (%s): %s", tostring(ann.author or "Admin"), tostring(ann.text or "")), UIKit.Theme.Amber)
		return
	end
	if newState.inMenu then
		if MainMenu.IsOpen() then MainMenu.UpdateSummary(newState.menu)
		elseif not currentState then enterMenu(newState.menu, "Title") end
		return
	end
	currentState = newState
	WorkshopMotion.SetState(newState)
	require(script.Parent.DeskTools).Equip(newState.equippedTool or "CheapIron")
	Cabinet.Sync(newState)
	if newState.serverTime then
		serverTimeOffset = newState.serverTime - os.time()
	end

	if newState.difficultyId ~= nil then
		GarageAudio.SetWorkshopActive(true)
		if MainMenu.IsOpen() then
			MainMenu.Close()
		end
		screenGui.Enabled = true
	end

	updateTopHUD()
	updateWorldScreens()
	ComputerOS.Render(currentState)
	Workbench3D.Refresh()
	syncPromptsAndModal()

	if type(newState.notifications) == "table" then
		for _, n in ipairs(newState.notifications) do
			if type(n) == "table" and n.id and not seenNotifIds[n.id] then
				seenNotifIds[n.id] = true
				local col = if n.kind == "error" or n.kind == "recall"
					then UIKit.Theme.Red
					elseif n.kind == "warn" then UIKit.Theme.Amber
					elseif n.kind == "success" then UIKit.Theme.Green
					else UIKit.Theme.Cyan
				pushToast(tostring(n.text or ""), col)
			end
		end
	end
end

sendRequest = function(actionName: string, payload: { [string]: any }?): { [string]: any }
	local ok, res = pcall(function()
		return RequestRemote:InvokeServer(actionName, payload or {})
	end)
	if not ok or type(res) ~= "table" then
		return { ok = false, message = "Ошибка связи с сервером" }
	end
	if res.extra and res.extra.inMenu and not res.state then
		if res.extra.menu and res.extra.menu.isAdmin ~= nil then
			AdminPanel.SetAdmin(res.extra.menu.isAdmin == true)
		end
		enterMenu(res.extra.menu, actionName == "ResetSave" and "Title" or "Slots")
		if not res.ok and res.message then pushToast(res.message, UIKit.Theme.Amber) end
	elseif res.state then
		applyState(res.state)
	elseif res.extra and res.extra.menu and res.extra.menu.isAdmin ~= nil then
		AdminPanel.SetAdmin(res.extra.menu.isAdmin == true)
	end
	if res.extra and (res.extra.lcdMode or res.extra.lcdValue) then
		Workbench3D.UpdateMeterLCD(res.extra.lcdMode, res.extra.lcdValue)
	end
	return res
end

local function openStationPC(appId: string?)
	if MainMenu.IsOpen() or not currentState then
		return
	end
	if Workbench3D.IsOpen() then
		Workbench3D.Close()
	end
	Cabinet.Close()
	chooseWorkshop()
	if not ComputerOS.IsOpen() and not reserveChair("PC") then return end
	ComputerOS.Open(appId)
	syncPromptsAndModal()
end

local function openStationWorkbench()
	if MainMenu.IsOpen() or not currentState then
		return
	end
	if ComputerOS.IsOpen() then
		ComputerOS.Close()
	end
	Cabinet.Close()
	chooseWorkshop()
	if not Workbench3D.IsOpen() and not reserveChair("Bench") then return end
	Workbench3D.Open()
	syncPromptsAndModal()
end

guide = FirstOrderGuide.new(screenGui, function(destination)
	if destination == "Deliver" then
		if not currentState or not currentState.activeOrder or guide.delivering then return end
		guide.delivering = true
		local result = sendRequest("DeliverOrder")
		guide.delivering = false
		if not result.ok then pushToast(result.message or "Не удалось сдать заказ", UIKit.Theme.Amber) end
	elseif destination == "Shop" then openStationPC("Shop") elseif destination == "Desktop" then openStationPC() elseif destination == "OrderPC" then openStationPC("Orders") else openStationWorkbench() end
end, function()
	local result = sendRequest("SkipFirstOrder")
	if result.message then pushToast(result.message, if result.ok then UIKit.Theme.Cyan else UIKit.Theme.Amber) end
end, Workbench3D.GetFirstCue)

local pcButton = UIKit.MakeButton({
	Name = "QuickPC",
	Text = "ПК · OS",
	Size = UDim2.fromOffset(88, 30),
	BackgroundColor3 = UIKit.Theme.Accent,
	LayoutOrder = 1,
	OnClick = function()
		if ComputerOS.IsOpen() then
			ComputerOS.Close()
		else
			openStationPC()
		end
	end,
	Parent = rightGroup,
})

benchButton = UIKit.MakeButton({
	Name = "QuickWB",
	Text = "3D-Верстак",
	Size = UDim2.fromOffset(96, 30),
	BackgroundColor3 = UIKit.Theme.GreenDark,
	LayoutOrder = 2,
	OnClick = function()
		if Workbench3D.IsOpen() then
			Workbench3D.Close()
		else
			openStationWorkbench()
		end
	end,
	Parent = rightGroup,
})

local menuButton = UIKit.MakeButton({
	Name = "QuickMenu",
	Text = "Меню",
	Size = UDim2.fromOffset(64, 30),
	BackgroundColor3 = UIKit.Theme.PanelAlt,
	LayoutOrder = 3,
	OnClick = function()
		sendRequest("ReturnToMenu")
	end,
	Parent = rightGroup,
})

local function fitHUD()
	local width = screenGui.AbsoluteSize.X
	if width <= 0 then return end
	compactStats = width < 620
	layoutToasts()
	local stacked=width<980
	topBar.Size=UDim2.new(1,-24,0,if stacked then 78 else 42)
	centerGroup.Visible=true
	if stacked then
		centerGroup.AnchorPoint=Vector2.new(0.5,0)
		centerGroup.Position=UDim2.new(0.5,0,0,40)
		centerGroup.Size=UDim2.new(1,0,0,36)
	else
		centerGroup.AnchorPoint=Vector2.new(0.5,0)
		centerGroup.Position=UDim2.new(0.52,0,0,0)
		centerGroup.Size=UDim2.fromOffset(math.clamp(math.floor(width*0.30),280,410),36)
	end
	orderTicker.Position=UDim2.fromOffset(0,0)
	newsTicker.Position=UDim2.fromOffset(0,16)
	orderTicker.Size=UDim2.new(1,0,0,17)
	newsTicker.Size=UDim2.new(1,0,0,15)
	leftGroup.Size=UDim2.fromOffset(0,36)
	rightGroup.Size=UDim2.fromOffset(0,36)
	rightGroup.AutomaticSize=Enum.AutomaticSize.X
	powerLabel.Visible=not compactStats
	stockLabel.Visible=width>=1060
	if compactStats then rentAlertLabel.Visible=false end
	orderTicker.TextXAlignment=Enum.TextXAlignment.Center
	newsTicker.TextXAlignment=Enum.TextXAlignment.Center
	orderTicker.TextTruncate=Enum.TextTruncate.AtEnd
	newsTicker.TextTruncate=Enum.TextTruncate.AtEnd
	orderTicker.TextSize=13
	newsTicker.TextSize=11
	pcButton.Size=UDim2.fromOffset(if compactStats then 42 else 56,36)
	benchButton.Size=UDim2.fromOffset(if compactStats then 68 else 96,36)
	menuButton.Size=UDim2.fromOffset(if compactStats then 50 else 64,36)
	pcButton.Text="ПК"
	benchButton.Text=if Workbench3D.IsOpen() then "[TAB] Встать" else "Верстак"
	pcButton.BackgroundColor3=UIKit.Theme.Card
	benchButton.BackgroundColor3=if Workbench3D.IsOpen() then UIKit.Theme.Primary else UIKit.Theme.Card
	menuButton.BackgroundColor3=UIKit.Theme.Card
	updateTopHUD()
end
screenGui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fitHUD)
fitHUD()

local function getCurrentState()
	return currentState
end

MainMenu.Init(PlayerGui, sendRequest, function(state)
	applyState(state)
end, pushToast)

ComputerOS.Init(PlayerGui, sendRequest, getCurrentState, applyState, pushToast, syncPromptsAndModal, function(cmd)
	sendRequest(cmd or "ReturnToMenu")
end, openStationWorkbench)

Workbench3D.OnGuideInput = function()
	if guide and currentState then guide:Update(currentState, true, false) end
end
Workbench3D.Init(screenGui, sendRequest, getCurrentState, pushToast, syncPromptsAndModal)

Cabinet.Init(sendRequest,getCurrentState,syncPromptsAndModal)
AdminPanel.Init(PlayerGui, sendRequest, getCurrentState, pushToast, function()
	return MainMenu.IsOpen() or ComputerOS.IsOpen() or Workbench3D.IsOpen()
end)
-- World ProximityPrompt hooks
ProximityPromptService.PromptTriggered:Connect(function(prompt, triggerPlayer)
	if triggerPlayer ~= LocalPlayer then
		return
	end
	local station = prompt:GetAttribute("Station")
	if station then chooseWorkshop(prompt) end
	if not station and prompt.Parent and prompt.Parent.Parent then
		if prompt.Parent.Parent.Name == "WorkbenchStation" then
			station = "Workbench"
		elseif prompt.Parent.Parent.Name == "OrderPC" then
			station = "OrderPC"
		end
	end
	if station == "Workbench" then
		openStationWorkbench()
	elseif station == "ToolCart" then
		if currentState and not MainMenu.IsOpen() then Cabinet.Open() end
	elseif station == "OrderPC" then
		openStationPC()
	end
end)

-- Tab exits ComputerOS (Workbench3D handles its own Tab); F toggles fullscreen in ComputerOS
UserInputService.InputBegan:Connect(function(input, gp)
	if UserInputService:GetFocusedTextBox() then
		return
	end
	if input.KeyCode == Enum.KeyCode.Tab and ComputerOS.IsOpen() then
		ComputerOS.Close()
		return
	end
	if gp then
		return
	end
	if input.KeyCode == Enum.KeyCode.F and ComputerOS.IsOpen() then
		ComputerOS.SetFullscreen(not ComputerOS.IsFullscreen())
	end
end)

PushEvent.OnClientEvent:Connect(function(snap)
	applyState(snap)
end)

-- Live 1Hz countdown refresh
task.spawn(function()
	while true do
		task.wait(1)
		if currentState then
			chooseWorkshop()
			updateTopHUD()
			guide:Update(currentState, Workbench3D.IsOpen(), ComputerOS.IsOpen())
			updateWorldScreens()
			if ComputerOS.IsOpen() then
				ComputerOS.Render(currentState)
			end
		end
	end
end)

-- Initial MainMenu boot sync
task.spawn(function()
	local res = sendRequest("GetMenuState")
	if not MainMenu.IsOpen() then
		enterMenu(res.extra and res.extra.menu or { dataStoreStatus = "unavailable" }, "Title")
	else
		MainMenu.UpdateSummary(res.extra and res.extra.menu)
	end
end)

-- Clean cross-VM BindableFunction hook for E2E Playtest verification
local testHook = Instance.new("BindableFunction")
testHook.Name = "TF_TestHook"
testHook.OnInvoke = function(cmd: string, a: any, b: any)
	if cmd == "GetState" then
		return getCurrentState()
	elseif cmd == "GetMenuState" then
		return MainMenu.GetState()
	elseif cmd == "OpenMenuScreen" then
		MainMenu.Open(MainMenu.GetState().summary, a or "Slots")
		return true
	elseif cmd == "ReturnToMenu" then
		return sendRequest("ReturnToMenu")
	elseif cmd == "OpenWorkbench" then
		openStationWorkbench()
		return true
	elseif cmd == "CloseWorkbench" then
		Workbench3D.Close()
		syncPromptsAndModal()
		return true
	elseif cmd == "OpenPC" or cmd == "OpenOS" then
		openStationPC(a)
		return true
	elseif cmd == "OpenOSApp" then
		if not ComputerOS.IsOpen() then openStationPC(a) else ComputerOS.FocusOrOpenApp(a) end
		return true
	elseif cmd == "ClosePC" or cmd == "CloseOS" then
		ComputerOS.Close()
		syncPromptsAndModal()
		return true
	elseif cmd == "ToggleOSFullscreen" then
		if a ~= nil then
			ComputerOS.SetFullscreen(a == true)
		else
			ComputerOS.SetFullscreen(not ComputerOS.IsFullscreen())
		end
		return ComputerOS.GetDebugState()
	elseif cmd == "GetOSState" then
		return ComputerOS.GetDebugState()
	elseif cmd == "SetPCZoom" then
		ComputerOS.SetPCZoom(a)
		return ComputerOS.GetDebugState()
	elseif cmd == "SetWorkbenchZoom" then
		Workbench3D.SetZoom(a)
		return Workbench3D.GetDebugState()
	elseif cmd == "GetWorkbenchState" then
		return Workbench3D.GetDebugState()
	elseif cmd == "PushToast" then
		pushToast(tostring(a or ""), b)
		return true
	elseif cmd == "ToggleAdminPanel" then
		AdminPanel.Toggle()
		return AdminPanel.GetDebugState()
	elseif cmd == "SetAdminTab" then
		AdminPanel.SetTab(tostring(a or "Player"))
		return AdminPanel.GetDebugState()
	elseif cmd == "GetAdminState" then
		return AdminPanel.GetDebugState()
	elseif cmd == "Request" then
		return sendRequest(a, b)
	end
	return nil
end
testHook.Parent = screenGui
