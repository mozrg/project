local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Registry = Shared:WaitForChild("Registry")
local Components = require(Registry:WaitForChild("Components"))
local Boards = require(Registry:WaitForChild("Boards"))
local Tools = require(Registry:WaitForChild("Tools"))

local UIKit = require(script.Parent:WaitForChild("UIKit"))
local FirstOrderGuide = require(script.Parent:WaitForChild("FirstOrderGuide"))
local SoundFX = require(script.Parent:WaitForChild("SoundFX"))
local GarageAudio = require(script.Parent:WaitForChild("GarageAudio"))
local GameSettings = require(script.Parent:WaitForChild("GameSettings"))

local StationMotion=require(script.Parent.StationPresentation)
local MessagesApp = require(script.Parent:WaitForChild("MessagesApp"))
local CompetitionApp = require(script.Parent:WaitForChild("CompetitionApp"))
local BusinessApp = require(script.Parent:WaitForChild("BusinessApp"))
local ComputerOS = {}

local APPS = {
	{ id = "Orders", title = "Биржа", fullTitle = "Foundry Exchange : Биржа заказов", urlTitle = "Foundry Exchange", icon = "", color = Color3.fromRGB(43, 91, 132) },
	{ id = "Messages", title = "Сообщения", fullTitle = "Foundry Messages : Переписки с клиентами", urlTitle = "Сообщения", icon = "", color = Color3.fromRGB(158, 69, 58) },
	{ id = "Shop", title = "Магазин", fullTitle = "ChipMart.pro : Каталог деталей", urlTitle = "ChipMart.pro", icon = "", color = Color3.fromRGB(45, 122, 77) },
	{ id = "Market", title = "Барахолка", fullTitle = "Барахолка.tech : Объявления", urlTitle = "Барахолка.tech", icon = "", color = Color3.fromRGB(200, 75, 49) },
	{ id = "GlobalTech", title = "Рынки", fullTitle = "GlobalTech : R&D, TechBench и Рынки", urlTitle = "Рынки и R&D", icon = "", color = Color3.fromRGB(43, 91, 132) },
	{ id = "Business", title = "Офис", fullTitle = "Foundry Office : Финансы, Бренд и Карьера", urlTitle = "Офис", icon = "", color = Color3.fromRGB(176, 122, 24) },
	{ id = "News", title = "Новости", fullTitle = "TechPulse Daily : Вестник", urlTitle = "TechPulse Daily", icon = "", color = Color3.fromRGB(165, 70, 50) },
	{ id = "Tools", title = "Терминал", fullTitle = "Терминал : электрощит", urlTitle = "Терминал", icon = "", color = Color3.fromRGB(43, 91, 132) },
	{ id = "Mail", title = "Почта", fullTitle = "Foundry Mail : Почта", urlTitle = "Почта", icon = "", color = Color3.fromRGB(43, 91, 132) },
	{ id = "Manual", title = "Справочник.txt", fullTitle = "Справочник.txt : Просмотр текста", urlTitle = "Справочник.txt", icon = "", color = Color3.fromRGB(74, 72, 67) },
}



local APP_ICONS: { [string]: string } = {
	Orders = "rbxassetid://120387345330309",
	Messages = "rbxassetid://123004182467688",
	Shop = "rbxassetid://124902991390197",
	Market = "rbxassetid://100770659712175",
	GlobalTech = "rbxassetid://98098576996902",
	Business = "rbxassetid://120387345330309",
	News = "rbxassetid://98098576996902",
	Tools = "rbxassetid://136795868263323",
	Mail = "rbxassetid://123004182467688",
	Manual = "rbxassetid://114097131897879",
	Browser = "rbxassetid://120387345330309",
	NewTab = "rbxassetid://120387345330309",
}

local PART_THUMBS: { [string]: string } = {
	PCB_Powerbank = "rbxassetid://124242629033074",
	PCB_AudioAmp = "rbxassetid://126443984248049",
	PCB_MiniUPS = "rbxassetid://112549229091935",
	PCB_GaN100W = "rbxassetid://96488233281423",
	PCB_DroneFC = "rbxassetid://128602330400179",
	Battery18650 = "rbxassetid://111225632980283",
	ControllerIC = "rbxassetid://134917593855156",
	Capacitor = "rbxassetid://112419250177891",
	USBC = "rbxassetid://120147598302446",
	ToroidCoil = "rbxassetid://131982617694228",
	MosfetTO220 = "rbxassetid://92166766844978",
	AudioJack35 = "rbxassetid://83469473726114",
	SMDFuse = "rbxassetid://125840288621753",
	GaNFet = "rbxassetid://71319499099027",
	TransformerHF = "rbxassetid://100737583272762",
	GyroIMU = "rbxassetid://132585551695108",
	Case_Powerbank = "rbxassetid://71867534999798",
	Case_AudioAmp = "rbxassetid://91676704276064",
	Case_MiniUPS = "rbxassetid://71725203040119",
	Case_GaN100W = "rbxassetid://129084637055019",
	Case_DroneFC = "rbxassetid://95134332647998",
}

local UNIFIED_WIN_THEME = {
	isLight = true,
	winBg = Color3.fromRGB(237, 234, 228),
	titleBg = Color3.fromRGB(43, 91, 132),
	titleText = Color3.fromRGB(242, 239, 233),
	border = Color3.fromRGB(74, 72, 67),
	accent = Color3.fromRGB(43, 91, 132),
}

local APP_THEMES: { [string]: { isLight: boolean, winBg: Color3, titleBg: Color3, titleText: Color3, border: Color3, accent: Color3 } } = {
	Orders = UNIFIED_WIN_THEME,
	Messages = UNIFIED_WIN_THEME,
	Shop = UNIFIED_WIN_THEME,
	Market = UNIFIED_WIN_THEME,
	GlobalTech = UNIFIED_WIN_THEME,
	Business = UNIFIED_WIN_THEME,
	News = UNIFIED_WIN_THEME,
	Tools = {
		isLight = false,
		winBg = Color3.fromRGB(28, 29, 32),
		titleBg = Color3.fromRGB(43, 91, 132),
		titleText = Color3.fromRGB(242, 239, 233),
		border = Color3.fromRGB(74, 72, 67),
		accent = Color3.fromRGB(43, 91, 132),
	},
	Mail = UNIFIED_WIN_THEME,
	Manual = UNIFIED_WIN_THEME,
	NewTab = UNIFIED_WIN_THEME,
}

local SERIF_FONT: Enum.Font = Enum.Font.Garamond
pcall(function()
	SERIF_FONT = (Enum.Font :: any).Merriweather
end)

local APPS_BY_ID: { [string]: any } = {}
for _, a in ipairs(APPS) do
	APPS_BY_ID[a.id] = a
end
APPS_BY_ID.Browser = { id = "Browser", title = "Браузер", fullTitle = "Foundry Browser", urlTitle = "Браузер", icon = "", color = Color3.fromRGB(43, 91, 132) }
APPS_BY_ID.NewTab = { id = "NewTab", title = "Новая вкладка", fullTitle = "Новая вкладка : Foundry Browser", urlTitle = "Новая вкладка", icon = "", color = Color3.fromRGB(43, 91, 132) }

local CANVAS_W = 1184
local CANVAS_H = 640

local osFullGui: ScreenGui? = nil
local osSurfaceGui: SurfaceGui? = nil
local seatedHudGui: ScreenGui? = nil
local monitorBezel: Frame? = nil
local monitorScreen: Frame? = nil
local pcPlateRef: BasePart? = nil
local bootOverlay: Frame? = nil
local bootLogLabel: TextLabel? = nil
local bootBarFill: Frame? = nil
local desktopArea: Frame? = nil
local iconsColumn: Frame? = nil
local windowsLayer: Frame? = nil
local taskbarAppsFrame: Frame? = nil
local startMenuPopup: Frame? = nil
local fullscreenBtn: TextButton? = nil
local trayCashLbl: TextLabel? = nil
local trayRepLbl: TextLabel? = nil
local trayKwLbl: TextLabel? = nil
local trayClockLbl: TextLabel? = nil
local watermarkLbl: TextLabel? = nil
local zoomBadgeLbl: TextLabel? = nil
local desktopWidgetStatusLbl: TextLabel? = nil
local desktopWidgetMoneyLbl: TextLabel? = nil

local iconBadges: { [string]: TextLabel } = {}
local openWindows: { [string]: { frame: Frame, body: Frame, titleBar: Frame, titleLbl: TextLabel, titleIco: ImageLabel, stroke: UIStroke?, minimized: boolean } } = {}
local liveTimerLabels: { { label: TextLabel, deadlineAt: number, prefix: string, suffix: string, normalCol: Color3, warnCol: Color3 } } = {}
local topZIndex = 20

local WEB_APP_IDS: { [string]: boolean } = {
	Mail=true,
	Orders = true,
	Messages = true,
	Shop = true,
	Market = true,
	GlobalTech = true,
	Business = true,
	News = true,
	NewTab = true,
}

local isOpen = false
local isFullscreen = false
local savedFullscreenPref = false
local isPoweredOn = false
local isBooting = false
local bootRun = 0
local startMenuOpen = false
local busy = false
local shopDeliveryMode = "PickupCheck"
local shopKitCount = 1
local shopKitBoardId = "Powerbank20k"
local shopCategoryFilter = "All"
local selectedOrderId: string? = nil
local exchangeSort = "newest"
local siteView={channel="Площадка",search="",stockOnly=false,sellerTab="Устройства",marketFilter="Все"}
local mailFilter = "All"
local manualChapter = 0
local confirmReset = false
local serverTimeOffset = 0
local lastRenderSig = ""
local forceRenderNext = true

local browserTabs: { string } = {}
local activeBrowserTab = "Orders"
local browserHistory: { string } = {}
local browserHistoryIdx = 0

local activeDragWinId: string? = nil
local activeDragStartPtr = Vector2.zero
local activeDragStartPos = UDim2.new()

local refreshTaskbar: () -> ()
local openBrowserTab: (string, boolean?) -> ()
local closeBrowserTab: (string) -> ()
local navigateBrowserHistory: (number) -> ()

local pcRenderConn: RBXScriptConnection? = nil
local pcWheelConn: RBXScriptConnection? = nil
local pcZoomTarget = 0
local pcZoomAlpha = 0
local camFlyUntil = 0
local savedTransparencies: { [BasePart]: { trans: number, query: boolean } } = {}

local savedWalkSpeed = 16
local savedJumpPower = 50
local savedFov = 70

local sendRequest: ((string, { [string]: any }?) -> { [string]: any })? = nil
local getState: (() -> { [string]: any }?)? = nil
local applyState: (({ [string]: any }) -> ())? = nil
local pushToast: ((string, Color3?) -> ())? = nil
local onClosedCallback: (() -> ())? = nil
local onReturnMenuCallback: (() -> ())? = nil
local onWorkbenchCallback: (() -> ())? = nil

local function formatSeconds(sec: number): string
	local s = math.max(0, math.floor(sec))
	return string.format("%02d:%02d", math.floor(s / 60), s % 60)
end

local function makeBox(props: { [string]: any }): Frame
	local f = Instance.new("Frame")
	f.Name = props.Name or "Box"
	f.Size = props.Size or UDim2.fromScale(1, 1)
	f.Position = props.Position or UDim2.new()
	f.AnchorPoint = props.AnchorPoint or Vector2.zero
	f.BackgroundColor3 = props.Bg or Color3.fromRGB(255, 255, 255)
	f.BackgroundTransparency = props.Trans or 0
	f.BorderSizePixel = 0
	if props.AutomaticSize then
		f.AutomaticSize = props.AutomaticSize
	end
	if props.Clips ~= nil then
		f.ClipsDescendants = props.Clips
	end
	if props.LayoutOrder then
		f.LayoutOrder = props.LayoutOrder
	end
	if props.ZIndex then
		f.ZIndex = props.ZIndex
	end
	if props.Corner and props.Corner > 0 then
		UIKit.AddCorner(f, props.Corner)
	end
	if props.StrokeCol then
		local st = Instance.new("UIStroke")
		st.Color = props.StrokeCol
		st.Thickness = props.StrokeThick or 1
		st.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		st.Parent = f
	end
	if props.Pad then
		local p = props.Pad
		UIKit.AddPadding(f, if type(p) == "number" then p else p[1], if type(p) == "number" then p else p[2])
	end
	f.Parent = props.Parent
	return f
end

local function makeLbl(props: { [string]: any }): TextLabel
	local l = Instance.new("TextLabel")
	l.Name = props.Name or "Label"
	l.Text = props.Text or ""
	l.Size = props.Size or UDim2.new(1, 0, 0, 18)
	l.Position = props.Position or UDim2.new()
	l.AnchorPoint = props.AnchorPoint or Vector2.zero
	l.BackgroundTransparency = if props.Bg then (props.Trans or 0) else 1
	if props.Bg then
		l.BackgroundColor3 = props.Bg
		l.BorderSizePixel = 0
	end
	l.TextColor3 = props.Color or Color3.fromRGB(15, 23, 42)
	l.Font = props.Font or Enum.Font.GothamMedium
	l.TextSize = props.TextSize or 12
	l.TextXAlignment = props.AlignX or Enum.TextXAlignment.Left
	l.TextYAlignment = props.AlignY or Enum.TextYAlignment.Center
	l.TextWrapped = if props.Wrap == nil then true else props.Wrap
	if props.Truncate then
		l.TextTruncate = Enum.TextTruncate.AtEnd
	end
	if props.AutomaticSize then
		l.AutomaticSize = props.AutomaticSize
	end
	if props.LayoutOrder then
		l.LayoutOrder = props.LayoutOrder
	end
	if props.ZIndex then
		l.ZIndex = props.ZIndex
	end
	if props.Corner and props.Corner > 0 then
		UIKit.AddCorner(l, props.Corner)
	end
	if props.PadX then
		UIKit.AddPadding(l, props.PadX, props.PadY or 2)
	end
	l.Parent = props.Parent
	return l
end

local function makeBtn(props: { [string]: any }): TextButton
	local b = Instance.new("TextButton")
	b.Name = props.Name or "Btn"
	b.Text = props.Text or ""
	b.Size = props.Size or UDim2.fromOffset(120, 28)
	b.Position = props.Position or UDim2.new()
	b.AnchorPoint = props.AnchorPoint or Vector2.zero
	b.BackgroundColor3 = props.Bg or Color3.fromRGB(37, 99, 235)
	b.BackgroundTransparency = props.Trans or 0
	b.TextColor3 = props.Color or Color3.new(1, 1, 1)
	b.Font = props.Font or Enum.Font.GothamBold
	b.TextSize = props.TextSize or 12
	b.BorderSizePixel = 0
	b.AutoButtonColor = not props.Disabled
	b.Active = not props.Disabled
	if props.AlignX then
		b.TextXAlignment = props.AlignX
	end
	if props.LayoutOrder then
		b.LayoutOrder = props.LayoutOrder
	end
	if props.ZIndex then
		b.ZIndex = props.ZIndex
	end
	if props.AutomaticSize then
		b.AutomaticSize = props.AutomaticSize
	end
	if props.PadX then
		UIKit.AddPadding(b, props.PadX, props.PadY or 0)
	end
	UIKit.AddCorner(b, props.Corner or 6)
	if props.StrokeCol then
		local st = Instance.new("UIStroke")
		st.Color = props.StrokeCol
		st.Thickness = 1
		st.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		st.Parent = b
	end
	b.Parent = props.Parent
	if props.OnClick and not props.Disabled then
		b.Activated:Connect(props.OnClick)
	end
	return b
end

local function makeScrollPane(props: { [string]: any }): ScrollingFrame
	local s = Instance.new("ScrollingFrame")
	s.Name = props.Name or "Scroll"
	s.Size = props.Size or UDim2.fromScale(1, 1)
	s.Position = props.Position or UDim2.new()
	s.BackgroundColor3 = props.Bg or Color3.new(1, 1, 1)
	s.BackgroundTransparency = if props.Bg then (props.Trans or 0) else 1
	s.BorderSizePixel = 0
	s.ScrollBarThickness = 5
	s.ScrollBarImageColor3 = props.BarCol or Color3.fromRGB(148, 163, 184)
	s.AutomaticCanvasSize = Enum.AutomaticSize.Y
	s.CanvasSize = UDim2.new()
	s.ScrollingDirection = Enum.ScrollingDirection.Y
	if props.Pad then
		UIKit.AddPadding(s, if type(props.Pad) == "number" then props.Pad else props.Pad[1], if type(props.Pad) == "number" then props.Pad else props.Pad[2])
	end
	if props.ListGap ~= nil then
		local ll = Instance.new("UIListLayout")
		ll.Padding = UDim.new(0, props.ListGap)
		ll.SortOrder = Enum.SortOrder.LayoutOrder
		ll.Parent = s
	end
	s.Parent = props.Parent
	return s
end

local function makeThumbImg(parent: Instance, imgId: string, szPx: number, bg: Color3, borderCol: Color3?, order: number?, itemId: string?): Frame
	local f = makeBox({
		Size = UDim2.fromOffset(szPx, szPx),
		Bg = bg,
		Corner = 8,
		StrokeCol = borderCol,
		Clips = true,
		LayoutOrder = order,
		Parent = parent,
	})
	if itemId then
		local model=game.ReplicatedStorage.Shared.Assets.Components:FindFirstChild(itemId)
		if model then
			local view=Instance.new("ViewportFrame")
			view.Size=UDim2.fromScale(1,1)
			view.BackgroundTransparency=1
			view.Ambient=Color3.fromRGB(170,177,188)
			view.LightDirection=Vector3.new(-1,-1,-.5)
			view.Parent=f
			local copy=model:Clone()
			copy:PivotTo(CFrame.identity)
			copy.Parent=view
			local box,size=copy:GetBoundingBox()
			local camera=Instance.new("Camera")
			camera.FieldOfView=34
			camera.CFrame=CFrame.lookAt(box.Position+Vector3.new(.85,1,1.35).Unit*size.Magnitude*1.64,box.Position)
			camera.Parent=view
			view.CurrentCamera=camera
			return f
		end
	end
	local im = Instance.new("ImageLabel")
	im.Size = UDim2.fromScale(1, 1)
	im.BackgroundTransparency = 1
	im.Image = imgId
	im.ScaleType = Enum.ScaleType.Fit
	im.Parent = f
	return f
end

local function makeRow(parent: Instance, order: number, spacing: number?): Frame
	local f = Instance.new("Frame")
	f.Size = UDim2.new(1, 0, 0, 0)
	f.AutomaticSize = Enum.AutomaticSize.Y
	f.BackgroundTransparency = 1
	f.LayoutOrder = order
	f.Parent = parent
	local l = UIKit.MakeList(f, spacing or 8, Enum.FillDirection.Horizontal)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	return f
end

local function countHealthy(inv: { any }?): { [string]: number }
	local map = {}
	for _, p in ipairs(inv or {}) do
		if p.defect ~= "Rock" and p.defect ~= "Full" then
			map[p.itemId] = (map[p.itemId] or 0) + 1
		end
	end
	return map
end

local function getKitSpec(boardId: string): ({ { id: string, label: string, need: number } }, number)
	local cfg = Boards.List[boardId] or Boards.List.Powerbank20k
	local counts: { [string]: number } = {}
	local order: { string } = {}
	local pcbId = cfg.BoardComponentId or "PCB_Powerbank"
	counts[pcbId] = 1
	table.insert(order, pcbId)
	local totalNeed = 1
	for _, s in ipairs(cfg.Sockets or {}) do
		local cid = s.ComponentId
		if cid then
			if not counts[cid] then
				counts[cid] = 0
				table.insert(order, cid)
			end
			counts[cid] += 1
			totalNeed += 1
		end
	end
	if cfg.CaseComponentId then
		local caseId = cfg.CaseComponentId
		if not counts[caseId] then
			counts[caseId] = 0
			table.insert(order, caseId)
		end
		counts[caseId] += 1
		totalNeed += 1
	end
	local spec = {}
	for _, cid in ipairs(order) do
		local cCfg = Components.List[cid] or {}
		table.insert(spec, {
			id = cid,
			label = cCfg.ShortName or cid,
			need = counts[cid],
		})
	end
	return spec, totalNeed
end

local function invoke(action: string, payload: { [string]: any }?)
	if busy or not sendRequest then
		return nil
	end
	busy = true
	local res = sendRequest(action, payload)
	busy = false
	if res then
		forceRenderNext = true
		if res.state and applyState then
			applyState(res.state)
		end
		if res.message and res.message ~= "" and pushToast then
			pushToast(res.message, if res.ok then UIKit.Theme.Green else UIKit.Theme.Red)
		end
		if res.ok and (action == "BuyComponent" or action == "BuyKits" or action == "BuyMissingKit" or action == "PayRent" or action == "BuyTool" or action == "SetStationTemp" or action == "UpgradePower" or action == "SellFleaMarket" or action == "SellFinishedDevice" or action == "DeliverOrder") then
			SoundFX.Cash()
		end
		ComputerOS.Render(getState and getState() or nil)
	end
	return res
end

local WEB_SITES: { [string]: { id: string, label: string, accent: Color3, domain: string, desc: string } } = {
	Orders = { id = "Orders", label = "Foundry Exchange", accent = Color3.fromRGB(59, 130, 246), domain = "foundry.exchange", desc = "Биржа контрактов на сборку электроники и отклики" },
	Messages = { id = "Messages", label = "Сообщения", accent = Color3.fromRGB(200, 75, 49), domain = "messages.foundry.local", desc = "Переписки с клиентами, торг, бронь и сметы" },
	Shop = { id = "Shop", label = "ChipMart.pro", accent = Color3.fromRGB(5, 150, 105), domain = "chipmart.pro", desc = "Поставщик плат PCB и радиодеталей оптом и в розницу" },
	Market = { id = "Market", label = "Барахолка.tech", accent = Color3.fromRGB(109, 40, 217), domain = "baraholka.tech", desc = "P2P сбыт готовых сборок перекупам и продажа остатков" },
	GlobalTech = { id = "GlobalTech", label = "GlobalTech R&D", accent = Color3.fromRGB(43, 91, 132), domain = "global.foundry.local", desc = "R&D, TechBench рекорды, тендеры и мировые рынки" },
	Business = { id = "Business", label = "Foundry Office", accent = Color3.fromRGB(176, 122, 24), domain = "office.foundry.local", desc = "Финансы, кредиты, бренд, персонал, фьючерсы и карьера" },
	News = { id = "News", label = "TechPulse Daily", accent = Color3.fromRGB(220, 38, 38), domain = "techpulse.daily", desc = "Автоматическая лента событий рынка и биржевых котировок" },
	Mail={id="Mail",label="Foundry Mail",accent=Color3.fromRGB(158,69,58),domain="mail.foundry.local",desc="Счета мастерской, претензии и спасение отзывов"},
	NewTab = { id = "NewTab", label = "Новая вкладка", accent = Color3.fromRGB(37, 99, 235), domain = "browser://newtab", desc = "Экспресс-панель закладок" },
}

-- =========================================================================
-- APP DESIGN HELPERS (MULTI-TAB WEB CHROME + NATIVE DESKTOP HEADERS)
-- =========================================================================
local function makeWebChrome(body: Frame, activeId: string, domain: string, _isLight: boolean, statusText: string?, statusBg: Color3?, statusFg: Color3?): Frame
	local chromeBg = UIKit.Theme.Chrome
	local barBg = UIKit.Theme.Paper
	local urlBg = UIKit.Theme.PaperAlt
	local txtCol = UIKit.Theme.Ink
	local mutedCol = UIKit.Theme.InkMuted
	local borderCol = UIKit.Theme.BorderPaper

	local wrap = makeBox({
		Name = "WebChrome",
		Size = UDim2.new(1, 0, 0, 64),
		Bg = chromeBg,
		Parent = body,
	})

	-- Dynamic Tab Strip (renders only open browserTabs + '+' new tab button)
	local tabStrip = makeBox({
		Name = "WebTabStrip",
		Size = UDim2.new(1, 0, 0, 28),
		Bg = chromeBg,
		Pad = { 8, 3 },
		Parent = wrap,
	})
	local tl = UIKit.MakeList(tabStrip, 4, Enum.FillDirection.Horizontal)
	tl.VerticalAlignment = Enum.VerticalAlignment.Bottom

	for idx, tabId in ipairs(browserTabs) do
		local site = WEB_SITES[tabId] or WEB_SITES.Orders
		local isCur = (tabId == activeId)
		local tabPill = makeBox({
			Name = "WebTab_" .. tabId,
			Size = UDim2.new(1 / #browserTabs, -4 - 28 / #browserTabs, 0, if isCur then 25 else 22),
			Bg = if isCur then barBg else Color3.fromRGB(202, 197, 188),
			StrokeCol = borderCol,
			LayoutOrder = idx,
			Clips = true,
			Parent = tabStrip,
		})
		local tabLimit = Instance.new("UISizeConstraint")
		tabLimit.MaxSize = Vector2.new(152, 25)
		tabLimit.Parent = tabPill
		makeBtn({
			Name = "SelectTab_" .. tabId,
			Text = site.label,
			Size = UDim2.new(1, -22, 1, 0),
			Position = UDim2.fromOffset(4, 0),
			Bg = if isCur then barBg else Color3.fromRGB(202, 197, 188),
			Color = if isCur then txtCol else mutedCol,
			Font = if isCur then UIKit.FontBold else UIKit.FontSans,
			TextSize = 12,
			AlignX = Enum.TextXAlignment.Left,
			OnClick = function()
				SoundFX.Click(1.05)
				openBrowserTab(tabId, true)
			end,
			Parent = tabPill,
		})
		makeBtn({
			Name = "CloseTab_" .. tabId,
			Text = "×",
			Size = UDim2.fromOffset(18, 18),
			Position = UDim2.new(1, -2, 0.5, 0),
			AnchorPoint = Vector2.new(1, 0.5),
			Bg = if isCur then barBg else Color3.fromRGB(202, 197, 188),
			Color = mutedCol,
			TextSize = 12,
			OnClick = function()
				SoundFX.Click(0.95)
				closeBrowserTab(tabId)
			end,
			Parent = tabPill,
		})
	end

	makeBtn({
		Name = "BtnNewTab",
		Text = "+",
		Size = UDim2.fromOffset(24, 22),
		Bg = chromeBg,
		Color = txtCol,
		TextSize = 14,
		Corner = 6,
		LayoutOrder = 99,
		OnClick = function()
			SoundFX.Click(1.1)
			openBrowserTab("NewTab", true)
		end,
		Parent = tabStrip,
	})

	-- Address & Status row (36px)
	local addrRow = makeBox({
		Size = UDim2.new(1, 0, 0, 36),
		Position = UDim2.fromOffset(0, 28),
		Bg = barBg,
		StrokeCol = borderCol,
		Pad = { 8, 5 },
		Parent = wrap,
	})
	local rl = UIKit.MakeList(addrRow, 5, Enum.FillDirection.Horizontal)
	rl.VerticalAlignment = Enum.VerticalAlignment.Center

	local canBack = browserHistoryIdx > 1
	local canFwd = browserHistoryIdx < #browserHistory
	makeBtn({
		Name = "BtnBrowserBack",
		Text = "<",
		Size = UDim2.fromOffset(24, 24),
		Bg = urlBg,
		Color = if canBack then txtCol else mutedCol,
		TextSize = 12,
		LayoutOrder = 1,
		Disabled = not canBack,
		OnClick = function()
			SoundFX.Click(0.95)
			navigateBrowserHistory(-1)
		end,
		Parent = addrRow,
	})
	makeBtn({
		Name = "BtnBrowserFwd",
		Text = ">",
		Size = UDim2.fromOffset(24, 24),
		Bg = urlBg,
		Color = if canFwd then txtCol else mutedCol,
		TextSize = 12,
		LayoutOrder = 2,
		Disabled = not canFwd,
		OnClick = function()
			SoundFX.Click(0.95)
			navigateBrowserHistory(1)
		end,
		Parent = addrRow,
	})

	local pillW = if statusText then -211 else -74
	local urlPill = makeBox({
		Size = UDim2.new(1, pillW, 0, 26),
		Bg = urlBg,
		Corner = 13,
		StrokeCol = borderCol,
		Pad = { 10, 0 },
		LayoutOrder = 4,
		Parent = addrRow,
	})
	local address=Instance.new("TextBox");address.Name="Address";address.Text=domain;address.ClearTextOnFocus=false;address.TextXAlignment=Enum.TextXAlignment.Left;address.Font=Enum.Font.Code;address.TextColor3=txtCol;address.TextSize=13;address.Size=UDim2.fromScale(1,1);address.BackgroundTransparency=1;address.Parent=urlPill
	address.FocusLost:Connect(function(enter)
		if not enter then address.Text=domain;return end
		local host=address.Text:lower():match("^%s*(.-)%s*$"):gsub("^https?://",""):match("^[^/]+")
		for id,site in WEB_SITES do if host==site.domain or address.Text==site.domain then openBrowserTab(id,true);return end end
		address.Text=domain;if pushToast then pushToast("Адрес не найден. Откройте сайт из закладок новой вкладки.",UIKit.Theme.Amber) end
	end)

	if statusText then
		makeLbl({
			Text = statusText,
			Size = UDim2.fromOffset(132, 24),
			Bg = statusBg or borderCol,
			Color = statusFg or txtCol,
			Font = UIKit.FontMono,
			TextSize = 11,
			AlignX = Enum.TextXAlignment.Center,
			Corner = 6,
			Wrap = false,
			LayoutOrder = 5,
			Parent = addrRow,
		})
	end

	return wrap
end

local function renderNewTabApp(body: Frame, _st: { [string]: any })
	makeWebChrome(body, "NewTab", "browser://newtab", true, "НОВАЯ ВКЛАДКА", Color3.fromRGB(219, 234, 254), Color3.fromRGB(29, 78, 216))
	local stage = makeBox({
		Size = UDim2.new(1, 0, 1, -64),
		Position = UDim2.fromOffset(0, 64),
		Bg = UIKit.Theme.Paper,
		Pad = 18,
		Parent = body,
	})
	makeLbl({
		Text = "Закладки",
		Size = UDim2.new(1, 0, 0, 22),
		Color = UIKit.Theme.Ink,
		Font = UIKit.FontBold,
		TextSize = 16,
		Parent = stage,
	})
	makeLbl({
		Text = "Сайты мастерской",
		Size = UDim2.new(1, 0, 0, 18),
		Position = UDim2.fromOffset(0, 24),
		Color = UIKit.Theme.InkMuted,
		TextSize = 12,
		Parent = stage,
	})
	local grid = makeBox({
		Size = UDim2.new(1, 0, 1, -56),
		Position = UDim2.fromOffset(0, 52),
		Trans = 1,
		Parent = stage,
	})
	local gl = Instance.new("UIGridLayout")
	gl.CellSize = UDim2.new(.232,0,.43,0)
	gl.CellPadding = UDim2.new(.022,0,.035,0)
	gl.SortOrder = Enum.SortOrder.LayoutOrder
	gl.Parent = grid

	for idx, siteId in ipairs({ "Orders", "Messages", "Shop", "Market", "GlobalTech", "Business", "Mail", "News" }) do
		local site = WEB_SITES[siteId]
		local cardBtn = Instance.new("TextButton")
		cardBtn.Name = "SpeedDial_" .. siteId
		cardBtn.Text = ""
		cardBtn.BackgroundColor3 = UIKit.Theme.PaperAlt
		cardBtn.BorderSizePixel = 0
		cardBtn.LayoutOrder = idx
		cardBtn.Parent = grid
		local stCol = Instance.new("UIStroke")
		stCol.Color = UIKit.Theme.BorderPaper
		stCol.Thickness = 1
		stCol.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		stCol.Parent = cardBtn

		local ico = Instance.new("ImageLabel")
		ico.Size = UDim2.fromOffset(38, 38)
		ico.Position = UDim2.fromOffset(14, 18)
		ico.BackgroundTransparency = 1
		ico.Image = APP_ICONS[siteId] or ""
		ico.Parent = cardBtn
		makeLbl({
			Text = site.label,
			Size = UDim2.new(1, -68, 0, 22),
			Position = UDim2.fromOffset(62, 16),
			Color = Color3.fromRGB(15, 23, 42),
			Font = Enum.Font.GothamBold,
			TextSize = 14,
			Parent = cardBtn,
		})
		makeLbl({
			Text = site.domain,
			Size = UDim2.new(1, -68, 0, 16),
			Position = UDim2.fromOffset(62, 38),
			Color = site.accent,
			Font = UIKit.FontMono,
			TextSize = 10,
			Parent = cardBtn,
		})
		makeLbl({
			Text = site.desc,
			Size = UDim2.new(1, -28, 0, 34),
			Position = UDim2.fromOffset(14, 68),
			Color = Color3.fromRGB(71, 85, 105),
			TextSize = 11,
			Parent = cardBtn,
		})
		cardBtn.Activated:Connect(function()
			SoundFX.Click(1.1)
			openBrowserTab(siteId, true)
		end)
	end
end

local function makeNativeHeader(body: Frame, titleText: string, subText: string, isLight: boolean, accentCol: Color3, statusText: string, statusBg: Color3, statusFg: Color3): Frame
	local hdrBg = if isLight then Color3.fromRGB(255, 255, 255) else Color3.fromRGB(22, 29, 39)
	local borderCol = if isLight then Color3.fromRGB(203, 213, 225) else Color3.fromRGB(45, 58, 76)
	local titleCol = if isLight then Color3.fromRGB(15, 23, 42) else Color3.fromRGB(241, 245, 249)
	local subCol = if isLight then Color3.fromRGB(100, 116, 139) else Color3.fromRGB(148, 163, 184)

	local hdr = makeBox({
		Name = "NativeHeader",
		Size = UDim2.new(1, 0, 0, 50),
		Bg = hdrBg,
		StrokeCol = borderCol,
		Pad = { 14, 6 },
		Parent = body,
	})
	makeBox({ Size = UDim2.new(0, 4, 1, 0), Position = UDim2.fromOffset(-14, -6), Bg = accentCol, Parent = hdr })

	makeLbl({
		Text = titleText,
		Size = UDim2.new(1, -180, 0, 20),
		Position = UDim2.fromOffset(2, 0),
		Color = titleCol,
		Font = Enum.Font.GothamBold,
		TextSize = 15,
		Wrap = false,
		Parent = hdr,
	})
	makeLbl({
		Text = subText,
		Size = UDim2.new(1, -180, 0, 16),
		Position = UDim2.fromOffset(2, 21),
		Color = subCol,
		Font = Enum.Font.GothamMedium,
		TextSize = 11,
		Wrap = false,
		Parent = hdr,
	})
	makeLbl({
		Text = statusText,
		Size = UDim2.fromOffset(162, 26),
		Position = UDim2.new(1, 0, 0.5, 0),
		AnchorPoint = Vector2.new(1, 0.5),
		Bg = statusBg,
		Color = statusFg,
		Font = UIKit.FontMono,
		TextSize = 11,
		AlignX = Enum.TextXAlignment.Center,
		Corner = 6,
		Wrap = false,
		Parent = hdr,
	})
	return hdr
end

-- =========================================================================
-- APP RENDERERS INSIDE OS WINDOWS
-- =========================================================================
local function registerLiveTimer(label: TextLabel, deadlineAt: number, prefix: string, suffix: string, normalCol: Color3, warnCol: Color3)
	table.insert(liveTimerLabels, {
		label = label,
		deadlineAt = deadlineAt,
		prefix = prefix,
		suffix = suffix,
		normalCol = normalCol,
		warnCol = warnCol,
	})
end

local function tickLiveTimers()
	local nowSrv = os.time() + serverTimeOffset
	for _, entry in ipairs(liveTimerLabels) do
		if entry.label and entry.label.Parent then
			local leftSec = math.max(0, (entry.deadlineAt or 0) - nowSrv)
			entry.label.Text = string.format("%s%s%s", entry.prefix, formatSeconds(leftSec), entry.suffix)
			entry.label.TextColor3 = if leftSec < 30 then entry.warnCol else entry.normalCol
		end
	end
end

local function repairReplacement(st)
	local board,order=st.activeBoard,st.activeOrder
	if st.repairLessonDone or not board or not order or order.kind~="Repair" or board.repairOrderId~=order.id then return end
	local _,_,mode,_,_,socket=require(script.Parent.RepairBenchGuide).step(board,st.inventory or {},nil)
	if socket then return socket,mode=="Hands" end
end

local function computeStateSig(st: { [string]: any }): string
	local replacement,ready=repairReplacement(st)
	local offer=replacement and st.market and st.market.Parts and st.market.Parts[replacement.componentId]
	local ord = st.availableOrders or {}
	local ordParts = {}
	for i, o in ipairs(ord) do
		ordParts[i] = tostring(o.id) .. ":" .. tostring(o.reward) .. ":" .. tostring(o.durationSec) .. ":" .. tostring(o.negotiated) .. ":" .. tostring(o.listedUntil) .. ":" .. tostring(o.listedAt)
	end
	local inspectedCount = 0
	for _, p in ipairs(st.inventory or {}) do
		if p.inspected then
			inspectedCount += 1
		end
	end
	local mkt = st.market or {}
	local ownedCount = 0
	for _, v in pairs(st.ownedTools or {}) do
		if v then
			ownedCount += 1
		end
	end
	local ao = st.activeOrder
	local ab = st.activeBoard
	local dlgSig = {}
	for i, d in ipairs(st.dialogues or {}) do
		local revSt = d.revisedEstimate and d.revisedEstimate.status or ""
		dlgSig[i] = table.concat({ tostring(d.id), tostring(d.status), tostring(d.unread), tostring(#(d.messages or {})), tostring(d.currentReward), revSt }, ":")
	end
	local revSig = {}
	for i, r in ipairs(st.reviews or {}) do
		revSig[i] = tostring(r.id) .. ":" .. tostring(r.stars) .. ":" .. tostring(r.canRescue) .. ":" .. tostring(r.rescued)
	end
	local comp = st.competition or {}
	local biz = st.business or {}
	return table.concat({
		tostring(math.floor(st.cash or 0)),
		string.format("%.2f", st.rating or 0),
		string.format("%.1f", st.powerLimitKw or 0),
		tostring(replacement and replacement.id),tostring(ready),tostring(offer and offer.Stock),tostring(offer and offer.ShopPrice),
		tostring(#(st.inventory or {})),
		tostring(inspectedCount),
		tostring(#(st.finishedDevices or {})),
		tostring(#(st.fleaListings or {})),
		tostring(#(st.donorOffers or {})),
		tostring(st.ownedEquipment and st.ownedEquipment.ThermalCam or false),
		tostring(#(st.reviews or {})),
		table.concat(revSig, ","),
		table.concat(dlgSig, ","),
		tostring(MessagesApp.GetSelectedId() or ""),
		CompetitionApp.GetViewState(),
		BusinessApp.GetViewState(),
		tostring(comp.revision or 0),
		tostring(biz.revision or 0),
		tostring(comp.genLevel or 1),
		tostring(st.rentDue or 0),
		tostring(st.rentAmount or 0),
		tostring(st.autoPayRent == true),
		tostring(st.completedOrders or 0),
		tostring(st.firstOrder or ""),
		tostring(ownedCount),
		tostring(st.equippedTool or ""),
		tostring(st.stationTempC or 350),
		tostring(ao and ao.id or "none"),
		tostring(ab and ab.tested or "none"),
		tostring(ab and ab.quality or "none"),
		tostring(ab and ab.caseInstalled or "none"),
		tostring(ab and ab.cased or "none"),
		tostring(shopCategoryFilter),
		tostring(st.pendingComplaint and st.pendingComplaint.reason or "none"),
		tostring(st.lastRentChange and st.lastRentChange.newAmount or "none"),
		tostring(mkt.EventTitle or ""),
		tostring(mkt.OrderPayoutMult or 1),
		tostring(mkt.Revision or 0),
		tostring(shopDeliveryMode),
		tostring(shopKitCount),
		tostring(shopKitBoardId),
		tostring(activeBrowserTab),
		table.concat(browserTabs, ","),
		tostring(selectedOrderId or ""),siteView.channel,siteView.search,siteView.sellerTab,siteView.marketFilter,
		tostring(mailFilter),
		tostring(manualChapter),
		tostring(confirmReset),
		table.concat(ordParts, ","),
	}, "|")
end

local function renderFirstOrder(body, st)
	makeWebChrome(body, "Orders", "foundry.exchange/contracts", false,
		"Учебный заказ", UIKit.Theme.PanelAlt, UIKit.Theme.Amber)

	local page=makeScrollPane({Name="FirstOrderContract",Position=UDim2.fromOffset(0,64),Size=UDim2.new(1,0,1,-64),Bg=Color3.fromRGB(234,238,231),Pad=15,ListGap=10,Parent=body})
	local function line(parent,text,size,height,order,color,font)
		return makeLbl({Text=text,TextSize=size,Size=UDim2.new(1,-6,0,height),LayoutOrder=order,Color=color,Font=font or Enum.Font.GothamMedium,Parent=parent})
	end
	local ink=Color3.fromRGB(28,55,47)
	local muted=Color3.fromRGB(62,85,74)
	local green=Color3.fromRGB(29,99,75)
	line(page,"Биржа заказов",25,35,0,ink,Enum.Font.GothamBold)
	local order=st.activeOrder or (st.availableOrders or {})[1]
	if not order then
		line(page, "Ищем учебный заказ…", 14, 30, 1, muted)
		return
	end
	local card=makeBox({Name="TrainingOrderCard",Bg=Color3.fromRGB(255,255,250),Corner=6,Pad=15,Size=UDim2.new(1,-6,0,0),AutomaticSize=Enum.AutomaticSize.Y,LayoutOrder=1,Parent=page})
	UIKit.MakeList(card,6)
	local ready=st.activeOrder and FirstOrderGuide.IsReady(st,order.boardId)
	local status = if ready then "Готов к выдаче" elseif st.activeOrder then "Заказ принят" else "Новая заявка"
	line(card,status.."   ·   "..order.clientName,14,22,1,muted)
	line(card,"Повербанк для Артёма",24,36,2,ink,Enum.Font.GothamBold)
	line(card,if ready then "Устройство прошло проверку. Сдайте его здесь, чтобы получить оплату." elseif st.activeOrder then "Теперь перейдите к верстаку. Плата и детали лежат в лотке." else "Артёму нужен внешний аккумулятор. Примите заявку, чтобы начать сборку.",16,54,3,ink)
	line(card,"Выплата   "..UIKit.FormatMoney(order.reward).."     ·     Без срока",14,26,4,green)
	makeBtn({Name="FirstOrderAction",Text=if ready then "Сдать заказ" elseif st.activeOrder then "Перейти к верстаку" else "Принять заказ",Size=UDim2.fromOffset(220,37),LayoutOrder=8,Bg=green,OnClick=function()
		if ready then invoke("DeliverOrder") elseif st.activeOrder then if onWorkbenchCallback then onWorkbenchCallback() end else invoke("AcceptOrder",{orderId=order.id}) end
	end,Parent=card})
end

local function renderOrdersApp(body: Frame, st: { [string]: any })
	if st.firstOrder == "active" then
		renderFirstOrder(body, st)
		return
	end
	local mult = (st.market and st.market.OrderPayoutMult) or 1.0
	local orders={}
	local counts={["Площадка"]=0,["Сборка"]=0,["Ремонт"]=0,["Личные"]=0}
	for _,offer in st.availableOrders or {} do
		local section=if offer.isDirect then "Личные" elseif offer.kind=="Repair" then "Ремонт" else "Сборка"
		counts[section]+=1
		if not offer.isDirect then counts["Площадка"]+=1 end
		if section==siteView.channel or (siteView.channel=="Площадка" and not offer.isDirect) then table.insert(orders,offer) end
	end
	table.sort(orders, function(a, b)
		local rankA, rankB
		if exchangeSort == "newest" then
			rankA, rankB = a.listedAt or 0, b.listedAt or 0
		elseif exchangeSort == "time" then
			rankA, rankB = a.durationSec or 0, b.durationSec or 0
		else
			rankA = (a.reward or 0) - (a.estMarketCost or 0)
			rankB = (b.reward or 0) - (b.estMarketCost or 0)
		end
		if rankA == rankB then return tostring(a.id) < tostring(b.id) end
		return rankA > rankB
	end)

	-- Resolve selected order ID cleanly
	local selOrder = nil
	for _, o in ipairs(orders) do
		if o.id == selectedOrderId then
			selOrder = o
			break
		end
	end
	if not selOrder and #orders > 0 then
		selOrder = orders[1]
		selectedOrderId = selOrder.id
	end

	makeWebChrome(
		body,
		"Orders",
		"http://exchange.local/orders",
		true,
		string.format("Спрос x%.2f", mult),
		UIKit.Theme.PaperAlt,
		UIKit.Theme.Ink
	)

	local stage = makeBox({
		Size = UDim2.new(1, 0, 1, -64),
		Position = UDim2.fromOffset(0, 64),
		Bg = UIKit.Theme.Paper,
		Pad = 10,
		Parent = body,
	})

	-- Left 58%: Order Book Table with integrated compact channel bar (matches v2 Browser mockup)
	local leftPane = makeBox({
		Size = UDim2.new(0.58, 0, 1, 0),
		Bg = UIKit.Theme.PaperAlt,
		StrokeCol = UIKit.Theme.BorderPaper,
		Clips = true,
		Parent = stage,
	})
	local leftHdr = makeBox({
		Size = UDim2.new(1, 0, 0, 36),
		Bg = UIKit.Theme.Chrome,
		Pad = { 8, 4 },
		Parent = leftPane,
	})
	local chBar = makeBox({ Size = UDim2.new(1, -138, 1, 0), Trans = 1, Parent = leftHdr })
	UIKit.MakeList(chBar, 4, Enum.FillDirection.Horizontal).VerticalAlignment = Enum.VerticalAlignment.Center
	for index, title in {"Площадка","Сборка","Ремонт","Личные"} do
		local active = siteView.channel == title
		local shortTitle = if title == "Площадка" then "Все" else title
		makeBtn({
			Name = "Channel"..index,
			Text = shortTitle.." "..counts[title],
			Size = UDim2.fromOffset(0, 26),
			AutomaticSize = Enum.AutomaticSize.X,
			Bg = if active then UIKit.Theme.Accent else UIKit.Theme.Paper,
			Color = if active then UIKit.Theme.Text else UIKit.Theme.Ink,
			StrokeCol = UIKit.Theme.BorderPaper,
			TextSize = 11,
			PadX = 10,
			LayoutOrder = index,
			OnClick = function() siteView.channel=title;selectedOrderId=nil;forceRenderNext=true;ComputerOS.Render(st) end,
			Parent = chBar,
		})
	end
	makeBtn({
		Name = "ExchangeSort",
		Text = if exchangeSort == "newest" then "Новые ↓" elseif exchangeSort == "margin" then "Прибыль ↓" else "Срок ↓",
		Position = UDim2.fromScale(1, 0.5),
		AnchorPoint = Vector2.new(1, 0.5),
		Bg = UIKit.Theme.Paper,
		OnClick = function()
			exchangeSort = if exchangeSort == "newest" then "margin" elseif exchangeSort == "margin" then "time" else "newest"
			forceRenderNext = true
			ComputerOS.Render(st)
		end,
		Size = UDim2.fromOffset(128, 26),
		Color = UIKit.Theme.Ink,
		StrokeCol = UIKit.Theme.BorderPaper,
		Font = UIKit.FontSans,
		TextSize = 11,
		Parent = leftHdr,
	})
	local cols = makeBox({
		Size = UDim2.new(1, 0, 0, 22),
		Position = UDim2.fromOffset(0, 36),
		Bg = UIKit.Theme.Chrome,
		Pad = { 10, 2 },
		Parent = leftPane,
	})
	makeLbl({ Text = "Заказ и клиент", Size = UDim2.new(0.52, 0, 1, 0), Font = Enum.Font.GothamBold, TextSize = 12, Color = Color3.fromRGB(70, 87, 77), Parent = cols })
	makeLbl({ Text = "Оплата", Size = UDim2.new(0.16, 0, 1, 0), Position = UDim2.fromScale(0.52, 0), Font = Enum.Font.GothamBold, TextSize = 12, Color = Color3.fromRGB(70, 87, 77), Parent = cols })
	makeLbl({ Text = "Прибыль ≈", Size = UDim2.new(0.16, 0, 1, 0), Position = UDim2.fromScale(0.68, 0), Font = Enum.Font.GothamBold, TextSize = 12, Color = Color3.fromRGB(70, 87, 77), Parent = cols })
	makeLbl({ Text = "Срок работы", Size = UDim2.new(0.16, 0, 1, 0), Position = UDim2.fromScale(0.84, 0), Font = Enum.Font.GothamBold, TextSize = 12, Color = Color3.fromRGB(70, 87, 77), AlignX = Enum.TextXAlignment.Right, Parent = cols })

	local bookScroll = makeScrollPane({
		Name = "OrdersBookScroll",
		Size = UDim2.new(1, 0, 1, -58),
		Position = UDim2.fromOffset(0, 58),
		Pad = 6,
		ListGap = 5,
		BarCol = Color3.fromRGB(51, 65, 85),
		Parent = leftPane,
	})

	if #orders == 0 then
		makeLbl({
			Text = if siteView.channel=="Личные" then "Пока нет личных обращений" else "В разделе пока нет контрактов",
			Size = UDim2.new(1, 0, 0, 40),
			Color = Color3.fromRGB(69, 90, 80),
			AlignX = Enum.TextXAlignment.Center,
			Parent = bookScroll,
		})
	else
		for rIdx, o in ipairs(orders) do
			local isSel = selOrder and selOrder.id == o.id
			local margin = (o.reward or 0) - (o.estMarketCost or 0)



			local rowBtn = Instance.new("TextButton")
			rowBtn.Name = "OrderRow_" .. tostring(rIdx)
			rowBtn.Size = UDim2.new(1, 0, 0, 52)
			rowBtn.BackgroundColor3 = if isSel then Color3.fromRGB(209, 223, 234) elseif rIdx % 2 == 1 then UIKit.Theme.Paper else UIKit.Theme.PaperAlt
			rowBtn.BorderSizePixel = 0
			rowBtn.Text = ""
			rowBtn.LayoutOrder = rIdx
			rowBtn.Parent = bookScroll
			local rStroke = Instance.new("UIStroke")
			rStroke.Color = if isSel then UIKit.Theme.Accent else UIKit.Theme.BorderPaper
			rStroke.Thickness = if isSel then 2 else 1
			rStroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
			rStroke.Parent = rowBtn

			makeLbl({Text=(o.boardName or "Изделие")..(if (o.quantity or 1)>1 then " ×"..o.quantity else ""),Size=UDim2.new(.51,-16,0,25),Position=UDim2.fromOffset(10,4),Color=Color3.fromRGB(28,52,42),Font=Enum.Font.GothamBold,TextSize=14,Wrap=false,Truncate=true,Parent=rowBtn})
			local service=if o.kind=="Repair" then "Ремонт" else "Сборка"
			makeLbl({Text=service.." · "..(o.clientName or "Клиент"),Size=UDim2.new(.51,-16,0,20),Position=UDim2.fromOffset(10,28),Color=Color3.fromRGB(70,90,77),TextSize=12,Wrap=false,Truncate=true,Parent=rowBtn})
			makeLbl({
				Text = UIKit.FormatMoney(o.reward),
				Size = UDim2.new(0.16, 0, 1, 0),
				Position = UDim2.fromScale(0.52, 0),
				Font = Enum.Font.GothamMedium,
				TextSize = 13,
				Color = Color3.fromRGB(22, 48, 40),
				Parent = rowBtn,
			})
			makeLbl({
				Text = (if margin >= 0 then "+" else "") .. UIKit.FormatMoney(margin),
				Size = UDim2.new(0.16, 0, 1, 0),
				Position = UDim2.fromScale(0.68, 0),
				Font = Enum.Font.GothamMedium,
				TextSize = 12,
				Color = if margin > 5 then Color3.fromRGB(17, 111, 67) elseif margin < 0 then Color3.fromRGB(163, 58, 39) else Color3.fromRGB(130, 93, 30),
				Parent = rowBtn,
			})
			makeLbl({
				Text = formatSeconds(o.durationSec or 180),
				Size = UDim2.new(0.14, 0, 1, 0),
				Position = UDim2.fromScale(0.84, 0),
				Font = Enum.Font.GothamMedium,
				TextSize = 12,
				Color = Color3.fromRGB(69, 90, 80),
				AlignX = Enum.TextXAlignment.Right,
				Parent = rowBtn,
			})

			rowBtn.Activated:Connect(function()
				SoundFX.Click(1.1)
				selectedOrderId = o.id
				forceRenderNext = true
				ComputerOS.Render(st)
			end)
		end
	end

	-- Right 40.5%: Inspector + Active Contract Terminal
	local rightPane = makeScrollPane({
		Name = "ContractDetails", ListGap = 8,
		Size = UDim2.new(0.405, 0, 1, 0),
		Position = UDim2.fromScale(0.595, 0),
		Parent = stage,
	})

	-- Selected Lot Inspector (Top 54%)
	local inspCard = makeBox({
		Size = UDim2.new(1, -7, 0, if selOrder and selOrder.kind=="Repair" then (if st.activeBoard then 356 else 302) else 250),
		Bg = UIKit.Theme.Paper,
		StrokeCol = UIKit.Theme.BorderPaper,
		Pad = 12,
		Parent = rightPane,
	})
	local headerColor = Color3.fromRGB(37, 110, 80)
	local offerDeadline = selOrder and selOrder.listedUntil
	local headerText = "Условия заказа"
	if offerDeadline then
		headerText = "До закрытия · " .. formatSeconds(math.max(0, offerDeadline - (os.time() + serverTimeOffset)))
	end
	local offerHeader = makeLbl({
		Text = headerText,
		Size = UDim2.new(1, -55, 0, 16),
		Font = Enum.Font.GothamBold,
		TextSize = 12,
		Color = headerColor,
		Truncate = true,
		Parent = inspCard,
	})
	if offerDeadline then
		registerLiveTimer(offerHeader, offerDeadline, "До закрытия · ", "", headerColor, Color3.fromRGB(163, 58, 39))
	end
	if selOrder then
		local margin = (selOrder.reward or 0) - (selOrder.estMarketCost or 0)
		local board = Boards.List[selOrder.boardId]
		local caseId = board and board.CaseComponentId
		if caseId then
			local preview = makeThumbImg(inspCard, PART_THUMBS[caseId] or "", 50, Color3.fromRGB(230,236,229), nil, nil, caseId)
			preview.Name = "ContractDevice"
			preview.AnchorPoint = Vector2.new(1,0)
			preview.Position = UDim2.fromScale(1,0)
		end
		makeLbl({
			Text = selOrder.boardName or "Изделие",
			Size = UDim2.new(1, if caseId then -56 else 0, 0, 22),
			Position = UDim2.fromOffset(0, 18),
			Color = Color3.fromRGB(22, 48, 40),
			Font = Enum.Font.GothamBold,
			TextSize = 15,
			Wrap = false,
			Truncate = true,
			Parent = inspCard,
		})
		makeLbl({
			Text = (selOrder.clientName or "Клиент").."  ·  "..(if selOrder.kind=="Repair" then "Ремонт" else "Сборка"),
			Size = UDim2.new(1, if caseId then -56 else 0, 0, 16),
			Truncate = true,
			Position = UDim2.fromOffset(0, 41),
			Color = Color3.fromRGB(69, 90, 80),
			TextSize = 11,
			Parent = inspCard,
		})

		local statsGrid = makeBox({
			Size = UDim2.new(1, 0, 0, 56),
			Position = UDim2.fromOffset(0, 64),
			Bg = Color3.fromRGB(232, 237, 229),
			Corner = 6,
			StrokeCol = Color3.fromRGB(193, 205, 194),
			Pad = { 10, 6 },
			Parent = inspCard,
		})
		makeLbl({ Text = "Оплата  " .. UIKit.FormatMoney(selOrder.reward), Size = UDim2.new(0.5, 0, 0, 18), Font = Enum.Font.GothamMedium, TextSize = 12, Color = Color3.fromRGB(22, 48, 40), Parent = statsGrid })
		makeLbl({ Text = "Детали ≈ " .. UIKit.FormatMoney(selOrder.estMarketCost), Size = UDim2.new(0.5, 0, 0, 18), Position = UDim2.fromScale(0.5, 0), Font = Enum.Font.GothamMedium, TextSize = 12, Color = Color3.fromRGB(69, 90, 80), Parent = statsGrid })
		makeLbl({
			Text = string.format("Прибыль ≈ %s%s", if margin >= 0 then "+" else "", UIKit.FormatMoney(margin)),
			Size = UDim2.new(0.5, 0, 0, 18),
			Position = UDim2.fromOffset(0, 22),
			Font = Enum.Font.GothamMedium,
			TextSize = 12,
			Color = if margin < 0 then Color3.fromRGB(163, 58, 39) elseif margin > 5 then Color3.fromRGB(17, 111, 67) else Color3.fromRGB(130, 93, 30),
			Parent = statsGrid,
		})
		makeLbl({
			Text = "Срок  " .. formatSeconds(selOrder.durationSec or 180),
			Size = UDim2.new(0.5, 0, 0, 18),
			Position = UDim2.new(0.5, 0, 0, 22),
			Font = Enum.Font.GothamMedium,
			TextSize = 12,
			Color = Color3.fromRGB(34, 101, 83),
			Parent = statsGrid,
		})

		if selOrder.kind=="Repair" then
			makeLbl({Text=if selOrder.symptom and selOrder.symptom~="" then selOrder.symptom.." · Откликнитесь и согласуйте ремонт в переписке." else "Клиент просит провести диагностику устройства.", Position=UDim2.fromOffset(0,122), Size=UDim2.new(1,0,0,44), TextSize=13, Wrap=true, Color=Color3.fromRGB(60,78,68), Parent=inspCard})
		end
		makeLbl({Text=string.format("%d шт.   ·   Аванс $%d%s",selOrder.quantity or 1,selOrder.prepay or 0,if selOrder.expiresOnMiss then "   ·   +35%, отмена при просрочке" else ""),Position=UDim2.fromOffset(0,if selOrder.kind=="Repair" then 164 else 119),Size=UDim2.new(1,0,0,38),Wrap=true,TextSize=12,Color=Color3.fromRGB(51,79,60),Parent=inspCard})
		local occupied=selOrder.kind=="Repair" and st.activeBoard~=nil
		if occupied then
			local b=st.activeBoard
			local title=b.boardName or (Boards.List[b.boardId] and Boards.List[b.boardId].Name) or "плата"
			makeLbl({Text="На верстаке: "..title..". "..(if b.cased and b.tested then "Сдайте изделие или упакуйте его на склад." else "Завершите текущую сборку, чтобы положить устройство клиента."),Position=UDim2.fromOffset(0,202),Size=UDim2.new(1,0,0,51),Wrap=true,TextSize=13,Color=Color3.fromRGB(114,71,32),Parent=inspCard})
		end
		local existingDlg = nil
		for _, d in ipairs(st.dialogues or {}) do
			if d.orderId == selOrder.id and d.status ~= "Closed" and d.status ~= "Declined" and d.status ~= "Expired" then
				existingDlg = d
				break
			end
		end
		local btnsBox = makeBox({
			Size = UDim2.new(1, 0, 0, 66),
			Position = UDim2.new(0, 0, 1, 0),
			AnchorPoint = Vector2.new(0, 1),
			Trans = 1,
			Parent = inspCard,
		})
		if existingDlg then
			makeBtn({
				Text = "Открыть переписку →",
				Size = UDim2.new(1, 0, 0, 32),
				Bg = UIKit.Theme.Accent,
				Color = UIKit.Theme.Text,
				OnClick = function()
					MessagesApp.SelectDialogue(existingDlg.id)
					openBrowserTab("Messages", true)
				end,
				Parent = btnsBox,
			})
		elseif selOrder.isDirect then
			makeBtn({
				Text = "Открыть личное сообщение",
				Size = UDim2.new(0.66, 0, 0, 30),
				Bg = UIKit.Theme.Primary,
				Color = UIKit.Theme.Text,
				OnClick = function()
					local res = invoke("OpenDirectDialogue", { orderId = selOrder.id })
					if res and res.extra and res.extra.dialogueId then
						MessagesApp.SelectDialogue(res.extra.dialogueId)
					end
					openBrowserTab("Messages", true)
				end,
				Parent = btnsBox,
			})
			makeBtn({
				Text = "Отклонить",
				Size = UDim2.new(0.31, 0, 0, 30),
				Position = UDim2.fromScale(1, 0),
				AnchorPoint = Vector2.new(1, 0),
				Bg = UIKit.Theme.Chrome,
				Color = UIKit.Theme.Ink,
				StrokeCol = UIKit.Theme.BorderPaper,
				OnClick = function() invoke("DeclineOrder", { orderId = selOrder.id }) end,
				Parent = btnsBox,
			})
		else
			makeBtn({
				Text = "Откликнуться (условия клиента)",
				Size = UDim2.new(0.66, 0, 0, 30),
				Bg = UIKit.Theme.Primary,
				Color = UIKit.Theme.Text,
				TextSize = 11,
				OnClick = function()
					local res = invoke("RespondToListing", {
						orderId = selOrder.id,
						proposedPrice = selOrder.reward,
						proposedDurationSec = selOrder.durationSec,
					})
					if res and res.ok then
						if res.extra and res.extra.dialogueId then
							MessagesApp.SelectDialogue(res.extra.dialogueId)
						end
						openBrowserTab("Messages", true)
					end
				end,
				Parent = btnsBox,
			})
			makeBtn({
				Text = "Скрыть",
				Size = UDim2.new(0.31, 0, 0, 30),
				Position = UDim2.fromScale(1, 0),
				AnchorPoint = Vector2.new(1, 0),
				Bg = UIKit.Theme.Chrome,
				Color = UIKit.Theme.Ink,
				StrokeCol = UIKit.Theme.BorderPaper,
				OnClick = function() invoke("DeclineOrder", { orderId = selOrder.id }) end,
				Parent = btnsBox,
			})
			makeBtn({
				Text = "Отклик: +15% цены",
				Size = UDim2.new(0.485, 0, 0, 28),
				Position = UDim2.fromOffset(0, 36),
				Bg = UIKit.Theme.Accent,
				Color = UIKit.Theme.Text,
				StrokeCol = UIKit.Theme.BorderPaper,
				TextSize = 11,
				OnClick = function()
					local res = invoke("RespondToListing", {
						orderId = selOrder.id,
						proposedPrice = math.round((selOrder.reward or 50) * 1.15),
						proposedDurationSec = selOrder.durationSec,
					})
					if res and res.ok then
						if res.extra and res.extra.dialogueId then
							MessagesApp.SelectDialogue(res.extra.dialogueId)
						end
						openBrowserTab("Messages", true)
					end
				end,
				Parent = btnsBox,
			})
			makeBtn({
				Text = "Отклик: +60с срока",
				Size = UDim2.new(0.485, 0, 0, 28),
				Position = UDim2.new(1, 0, 0, 36),
				AnchorPoint = Vector2.new(1, 0),
				Bg = UIKit.Theme.PaperAlt,
				Color = UIKit.Theme.Ink,
				StrokeCol = UIKit.Theme.BorderPaper,
				TextSize = 11,
				OnClick = function()
					local res = invoke("RespondToListing", {
						orderId = selOrder.id,
						proposedPrice = selOrder.reward,
						proposedDurationSec = (selOrder.durationSec or 180) + 60,
					})
					if res and res.ok then
						if res.extra and res.extra.dialogueId then
							MessagesApp.SelectDialogue(res.extra.dialogueId)
						end
						openBrowserTab("Messages", true)
					end
				end,
				Parent = btnsBox,
			})
		end
	else
		makeLbl({ Text = "Выберите контракт слева для инспекции и торга", Size = UDim2.new(1, 0, 0, 48), Position = UDim2.fromOffset(0, 28), Color = Color3.fromRGB(69, 90, 80), Parent = inspCard })
	end

	-- Active Contract Panel (Bottom 44%)
	local aoCard = makeBox({
		Size = UDim2.new(1, -7, 0, if st.activeOrder and st.activeOrder.kind=="Repair" then 182 elseif st.activeOrder then 132 else 90),
		LayoutOrder = if st.activeOrder then -1 else 2,
		Bg = if st.activeOrder then Color3.fromRGB(226, 238, 226) else Color3.fromRGB(249, 250, 246),
		Corner = 8,
		StrokeCol = if st.activeOrder then Color3.fromRGB(31, 119, 83) else Color3.fromRGB(193, 205, 194),
		Pad = 12,
		Parent = rightPane,
	})
	aoCard.Visible=st.activeOrder~=nil
	if st.activeOrder then
		local ao = st.activeOrder
		local leftSec = math.max(0, (ao.deadlineAt or 0) - (os.time() + serverTimeOffset))
		makeLbl({
			Text = if ao.isUrgent then "АКТИВНЫЙ КОНТРАКТ • СРОЧНО" else "АКТИВНЫЙ КОНТРАКТ",
			Size = UDim2.new(0.60, 0, 0, 16),
			Font = Enum.Font.GothamMedium,
			TextSize = 10,
			Color = if ao.isUrgent then Color3.fromRGB(130, 93, 30) else Color3.fromRGB(17, 111, 67),
			Parent = aoCard,
		})
		local timerLbl = makeLbl({
			Text = "ТАЙМЕР " .. formatSeconds(leftSec),
			Size = UDim2.new(0.40, 0, 0, 18),
			Position = UDim2.fromScale(1, 0),
			AnchorPoint = Vector2.new(1, 0),
			Font = Enum.Font.GothamMedium,
			TextSize = 12,
			AlignX = Enum.TextXAlignment.Right,
			Color = if leftSec < 30 then Color3.fromRGB(163, 58, 39) else Color3.fromRGB(17, 111, 67),
			Parent = aoCard,
		})
		registerLiveTimer(timerLbl, ao.deadlineAt or 0, "ТАЙМЕР ", "", Color3.fromRGB(17, 111, 67), Color3.fromRGB(163, 58, 39))

		makeLbl({
			Text = string.format("%s | %s", ao.clientName or "Клиент", ao.boardName or "Плата"),
			Size = UDim2.new(1, 0, 0, 22),
			Position = UDim2.fromOffset(0, 22),
			Color = Color3.fromRGB(22, 48, 40),
			Font = Enum.Font.GothamBold,
			TextSize = 14,
			Wrap = false,
			Truncate = true,
			Parent = aoCard,
		})
		makeLbl({
			Text = string.format("Оплата при сдаче: %s (аванс %s)", UIKit.FormatMoney(ao.reward-(ao.prepay or 0)), UIKit.FormatMoney(ao.prepay or 0)),
			Size = UDim2.new(1, 0, 0, 18),
			Position = UDim2.fromOffset(0, 46),
			Color = Color3.fromRGB(47, 91, 70),
			Font = Enum.Font.GothamMedium,
			TextSize = 11,
			Parent = aoCard,
		})

		if ao.kind=="Repair" then
			makeLbl({Text=ao.symptom.."  Измерьте детали на верстаке. Брак замените, пайку проверьте прозвонкой. Затем запустите ЛБП.", Position=UDim2.fromOffset(0,65), Size=UDim2.new(1,0,0,53), TextSize=12,Wrap=true,Parent=aoCard})
		end
		local canDeliver = FirstOrderGuide.IsReady(st, ao.boardId)
		local quantity=ao.quantity or 1
		local ready=0
		if quantity>1 then
			local b=st.activeBoard
			if b and b.boardId==ao.boardId and b.cased and b.tested and b.quality~="Poor" then ready+=1 end
			for _,d in st.finishedDevices or {} do if d.boardId==ao.boardId and d.quality~="Poor" then ready+=1 end end
			canDeliver=ready>=quantity
		end
		local needCase = not canDeliver
			and ao.kind ~= "Repair"
			and st.activeBoard ~= nil
			and st.activeBoard.boardId == ao.boardId
			and st.activeBoard.tested == true
			and st.activeBoard.quality ~= "Poor"
			and not st.activeBoard.cased
		local aoBtns = makeBox({
			Size = UDim2.new(1, 0, 0, 32),
			Position = UDim2.fromScale(0, 1),
			AnchorPoint = Vector2.new(0, 1),
			Trans = 1,
			Parent = aoCard,
		})
		makeBtn({
			Text = if quantity>1 then string.format("%s  %d/%d",if canDeliver then "Сдать партию" else "Готово",math.min(ready,quantity),quantity) elseif canDeliver then "Сдать изделие" elseif needCase then "Установите корпус и 4 винта" elseif ao.kind=="Repair" then "Начать диагностику" else "Соберите на верстаке",
			Size = UDim2.new(0.62, 0, 1, 0),
			Bg = if canDeliver then Color3.fromRGB(5, 150, 105) else Color3.fromRGB(193, 205, 194),
			Color = if canDeliver then Color3.new(1, 1, 1) else Color3.fromRGB(69, 90, 80),
			TextSize = 11,
			Disabled = not canDeliver and ao.kind~="Repair",
			OnClick = function() if canDeliver then invoke("DeliverOrder") elseif onWorkbenchCallback then onWorkbenchCallback() end end,
			Parent = aoBtns,
		})
		makeBtn({
			Text = "Сорвать (-реп.)",
			Size = UDim2.new(0.35, 0, 1, 0),
			Position = UDim2.fromScale(1, 0),
			AnchorPoint = Vector2.new(1, 0),
			Bg = Color3.fromRGB(153, 27, 27),
			TextSize = 11,
			OnClick = function() invoke("CancelActiveOrder") end,
			Parent = aoBtns,
		})
	else
		makeLbl({ Text = "АКТИВНЫЙ КОНТРАКТ", Size = UDim2.new(1, 0, 0, 16), Font = Enum.Font.GothamBold, TextSize = 12, Color = Color3.fromRGB(70, 87, 77), Parent = aoCard })
		makeLbl({
			Text = "Нет взятого заказа.\nПримите любой выгодный лот выше и перейдите на 3D-верстак для сборки.",
			Size = UDim2.new(1, 0, 0, 56),
			Position = UDim2.fromOffset(0, 26),
			Color = Color3.fromRGB(69, 90, 80),
			TextSize = 12,
			Parent = aoCard,
		})
	end
end

local function renderShopApp(body: Frame, st: { [string]: any })
	local MAX_TRAY = 36
	local invCount = #(st.inventory or {})
	local mktParts = (st.market and st.market.Parts) or {}
	local checkFee = if shopDeliveryMode == "PickupCheck" then 1 else 0

	makeWebChrome(
		body,
		"Shop",
		"chipmart.pro/catalog/" .. string.lower(shopKitBoardId),
		true,
		string.format("ЛОТОК %d/%d", invCount, MAX_TRAY),
		if invCount >= MAX_TRAY then Color3.fromRGB(254, 226, 226) else Color3.fromRGB(209, 250, 229),
		if invCount >= MAX_TRAY then Color3.fromRGB(185, 28, 28) else Color3.fromRGB(4, 120, 87)
	)

	local head=makeBox({Name="StoreHeader",Position=UDim2.fromOffset(0,64),Size=UDim2.new(1,0,0,41),Bg=UIKit.Theme.Chrome,StrokeCol=UIKit.Theme.BorderPaper,Pad={12,3},Parent=body})
	makeLbl({Text="ChipMart : Каталог радиодеталей",Font=UIKit.FontBold,TextSize=17,Size=UDim2.new(1,-155,1,0),Color=UIKit.Theme.Ink,Parent=head})
	makeBtn({Name="AvailableOnly",Text=if siteView.stockOnly then "В наличии: ДА" else "Только в наличии",Position=UDim2.new(1,-148,0,2),Size=UDim2.fromOffset(148,30),Bg=if siteView.stockOnly then UIKit.Theme.Accent else UIKit.Theme.PaperAlt,Color=if siteView.stockOnly then UIKit.Theme.Text else UIKit.Theme.Ink,StrokeCol=UIKit.Theme.BorderPaper,OnClick=function() siteView.stockOnly=not siteView.stockOnly;forceRenderNext=true;ComputerOS.Render(st) end,Parent=head})
		local socket,ready=repairReplacement(st)
	local contentTop=105
	if socket then
		local id=socket.componentId
		local cfg=Components.List[id]
		local offer=mktParts[id] or {}
		local price=(offer.ShopPrice or cfg.BasePrice or 1)+1
		local blocked=if ready then nil elseif invCount>=MAX_TRAY then "Лоток полон. Освободите место на верстаке." elseif (offer.Stock or 0)<1 then "Деталь закончилась в магазине. Дождитесь пополнения." elseif (st.cash or 0)<price then "Для покупки не хватает "..UIKit.FormatMoney(price-(st.cash or 0)).."." else nil
		local card=makeBox({Name="RepairPurchaseGuide",Position=UDim2.fromOffset(0,105),Size=UDim2.new(1,0,0,94),Bg=Color3.fromRGB(230,240,230),Pad={10,4},Parent=body})
		makeLbl({Name="Part",Text="Ремонт  ·  "..cfg.Name,Size=UDim2.new(1,0,0,22),Color=UIKit.Theme.Ink,Font=UIKit.FontBold,TextSize=16,Parent=card})
		makeLbl({Name="Instruction",Text=blocked or (if ready then "Замена в лотке. Вернитесь к верстаку и установите её в гнездо «"..(socket.label or socket.id).."»." else "Для гнезда «"..(socket.label or socket.id).."» нужна одна деталь. Проверка включена в цену."),Position=UDim2.fromOffset(0,23),Size=UDim2.new(1,0,0,29),Wrap=true,Color=UIKit.Theme.Ink,TextSize=13,Parent=card})
		makeBtn({Name="RepairPurchaseAction",Text=if ready then "К верстаку · установить" else "Купить замену · "..UIKit.FormatMoney(price),Position=UDim2.fromOffset(0,54),Size=UDim2.fromOffset(220,30),Bg=if blocked then UIKit.Theme.Chrome else UIKit.Theme.GreenDark,Color=if blocked then UIKit.Theme.Ink else UIKit.Theme.Text,Disabled=blocked~=nil,OnClick=function()
			local live=getState and getState() or st
			local current,hasPart=repairReplacement(live)
			if not current or current.componentId~=id or live.activeOrder.id~=st.activeOrder.id then ComputerOS.Render(live);return end
			if hasPart then
				if onWorkbenchCallback then onWorkbenchCallback() end
			else
				invoke("BuyComponent",{itemId=id,source="Shop",deliveryMode="PickupCheck"})
			end
		end,Parent=card})
		contentTop+=94
	end
	local stage=makeBox({Size=UDim2.new(1,0,1,-contentTop),Position=UDim2.fromOffset(0,contentTop),Bg=UIKit.Theme.Paper,Pad=8,Parent=body})

	-- Left 34%: Light Storefront Promo & Delivery Sidebar
	local side = makeBox({
		Size = UDim2.new(0.34, 0, 1, 0),
		Bg = UIKit.Theme.PaperAlt,
		StrokeCol = UIKit.Theme.BorderPaper,
		Pad = 10,
		Parent = stage,
	})

	makeLbl({
		Text = "Сборка комплекта",
		Size = UDim2.new(1, 0, 0, 20),
		Color = Color3.fromRGB(5, 150, 105),
		Font = Enum.Font.GothamBold,
		TextSize = 15,
		Parent = side,
	})
	makeLbl({
		Text = "Способ доставки деталей в лоток:",
		Size = UDim2.new(1, 0, 0, 16),
		Position = UDim2.fromOffset(0, 22),
		Color = Color3.fromRGB(71, 85, 105),
		TextSize = 11,
		Parent = side,
	})

	local delivRow = makeBox({ Size = UDim2.new(1, 0, 0, 30), Position = UDim2.fromOffset(0, 42), Trans = 1, Parent = side })
	makeBtn({
		Text = "С проверкой +$1",
		Size = UDim2.new(0.51, 0, 1, 0),
		Bg = if shopDeliveryMode == "PickupCheck" then UIKit.Theme.GreenDark else UIKit.Theme.Paper,
		Color = if shopDeliveryMode == "PickupCheck" then UIKit.Theme.Text else UIKit.Theme.Ink,
		StrokeCol = UIKit.Theme.BorderPaper,
		TextSize = 11,
		OnClick = function()
			shopDeliveryMode = "PickupCheck"
			forceRenderNext = true
			ComputerOS.Render(st)
		end,
		Parent = delivRow,
	})
	makeBtn({
		Text = "Почтой (риск!)",
		Size = UDim2.new(0.47, 0, 1, 0),
		Position = UDim2.fromScale(1, 0),
		AnchorPoint = Vector2.new(1, 0),
		Bg = if shopDeliveryMode == "Mail" then UIKit.Theme.Accent else UIKit.Theme.Paper,
		Color = if shopDeliveryMode == "Mail" then UIKit.Theme.Text else UIKit.Theme.Ink,
		StrokeCol = UIKit.Theme.BorderPaper,
		TextSize = 11,
		OnClick = function()
			shopDeliveryMode = "Mail"
			forceRenderNext = true
			ComputerOS.Render(st)
		end,
		Parent = delivRow,
	})

	-- Kit Box inside warm paper sidebar
	local kitCard = makeBox({
		Size = UDim2.new(1, 0, 1, -82),
		Position = UDim2.fromOffset(0, 82),
		Bg = UIKit.Theme.Paper,
		StrokeCol = UIKit.Theme.BorderPaper,
		Pad = 8,
		Parent = side,
	})
	local kitScroll = makeScrollPane({
		Name = "KitScroll",
		Size = UDim2.fromScale(1, 1),
		BarCol = Color3.fromRGB(16, 185, 129),
		Parent = kitCard,
	})
	kitScroll.ScrollBarThickness = 3

	local kitSpec, perKitNeed = getKitSpec(shopKitBoardId)
	local activeBoardCfg = Boards.List[shopKitBoardId] or Boards.List.Powerbank20k
	local counts = countHealthy(st.inventory)
	local fullKits = math.huge
	local missingOne = 0
	for _, k in ipairs(kitSpec) do
		local have = counts[k.id] or 0
		fullKits = math.min(fullKits, math.floor(have / k.need))
		missingOne += math.max(0, k.need - have)
	end
	if fullKits == math.huge then fullKits = 0 end

	local boardPicker = makeBox({ Size = UDim2.new(1, -4, 0, 44), Trans = 1, Parent = kitScroll })
	local bpGrid = Instance.new("UIGridLayout")
	bpGrid.CellSize = UDim2.new(0.32, 0, 0, 20)
	bpGrid.CellPadding = UDim2.fromOffset(3, 3)
	bpGrid.SortOrder = Enum.SortOrder.LayoutOrder
	bpGrid.Parent = boardPicker
	for bIdx, bSpec in ipairs({
		{ id = "Powerbank20k", short = "Powerbank" },
		{ id = "AudioAmpHiFi", short = "Hi-Fi" },
		{ id = "MiniUPS12V", short = "Мини-ИБП" },
		{ id = "GaN100W", short = "GaN 100W" },
		{ id = "DroneFC", short = "FPV F7" },
	}) do
		local isSel = (shopKitBoardId == bSpec.id)
		makeBtn({
			Name = "BtnKitBoard_" .. bSpec.id,
			Text = bSpec.short,
			Size = UDim2.new(0.32, 0, 0, 20),
			Bg = if isSel then UIKit.Theme.Accent else UIKit.Theme.PaperAlt,
			Color = if isSel then UIKit.Theme.Text else UIKit.Theme.Ink,
			StrokeCol = UIKit.Theme.BorderPaper,
			TextSize = 9,
			LayoutOrder = bIdx,
			OnClick = function()
				shopKitBoardId = bSpec.id
				forceRenderNext = true
				ComputerOS.Render(st)
			end,
			Parent = boardPicker,
		})
	end

	local kHead = makeBox({ Size = UDim2.new(1, -4, 0, 44), Position = UDim2.fromOffset(0, 48), Trans = 1, Parent = kitScroll })
	local pcbThumb = PART_THUMBS[activeBoardCfg.BoardComponentId or "PCB_Powerbank"] or PART_THUMBS.PCB_Powerbank
	makeThumbImg(kHead, pcbThumb, 42, Color3.new(1, 1, 1), Color3.fromRGB(167, 243, 208))
	makeLbl({
		Text = activeBoardCfg.Name or "Комплект",
		Size = UDim2.new(1, -48, 0, 26),
		Position = UDim2.fromOffset(48, 0),
		Color = Color3.fromRGB(6, 78, 59),
		Font = Enum.Font.GothamBold,
		TextSize = 11,
		Truncate = true,
		Parent = kHead,
	})
	makeLbl({
		Text = string.format("Готовых наборов: %d", fullKits),
		Size = UDim2.new(1, -48, 0, 16),
		Position = UDim2.fromOffset(48, 28),
		Color = Color3.fromRGB(4, 120, 87),
		Font = UIKit.FontMono,
		TextSize = 11,
		Parent = kHead,
	})

	-- Tray Kit Progress Mini Grid
	local pillsGrid = makeBox({ Size = UDim2.new(1, -4, 0, 62), Position = UDim2.fromOffset(0, 96), Trans = 1, Parent = kitScroll })
	local gl = Instance.new("UIGridLayout")
	gl.CellSize = UDim2.new(0.32, 0, 0, 18)
	gl.CellPadding = UDim2.fromOffset(3, 3)
	gl.SortOrder = Enum.SortOrder.LayoutOrder
	gl.Parent = pillsGrid
	for i, k in ipairs(kitSpec) do
		local have = counts[k.id] or 0
		makeLbl({
			Text = string.format("%s %d/%d", k.label, have, k.need),
			Bg = if have >= k.need then UIKit.Theme.GreenDark else UIKit.Theme.PaperAlt,
			Color = if have >= k.need then UIKit.Theme.Text else UIKit.Theme.Primary,
			Font = UIKit.FontMono,
			TextSize = 9,
			AlignX = Enum.TextXAlignment.Center,
			Truncate = true,
			Wrap = false,
			Corner = 4,
			LayoutOrder = i,
			Parent = pillsGrid,
		})
	end

	local singleKitCost = 0
	local batchStockOk = true
	for _, k in ipairs(kitSpec) do
		local cfg = Components.List[k.id] or {}
		local mp = mktParts[k.id] or {}
		local p = (mp.ShopPrice or cfg.BasePrice or 1) + checkFee
		singleKitCost += p * k.need
		if (mp.Stock or 0) < (k.need * shopKitCount) then
			batchStockOk = false
		end
	end
	local batchCost = singleKitCost * shopKitCount
	local needSlots = shopKitCount * perKitNeed
	local freeSlots = MAX_TRAY - invCount
	local batchSlotsOk = freeSlots >= needSlots
	local batchCashOk = (st.cash or 0) >= batchCost

	makeLbl({
		Text = "Количество комплектов:",
		Size = UDim2.new(1, -4, 0, 14),
		Position = UDim2.fromOffset(0, 162),
		Color = Color3.fromRGB(6, 95, 70),
		TextSize = 11,
		Parent = kitScroll,
	})

	local qtyRow = makeBox({ Size = UDim2.new(1, -4, 0, 26), Position = UDim2.fromOffset(0, 178), Trans = 1, Parent = kitScroll })
	makeBtn({
		Name = "BtnKitMinus",
		Text = "−",
		Size = UDim2.fromOffset(32, 26),
		Bg = Color3.new(1, 1, 1),
		Color = Color3.fromRGB(15, 23, 42),
		StrokeCol = Color3.fromRGB(203, 213, 225),
		Disabled = shopKitCount <= 1,
		OnClick = function()
			shopKitCount = math.max(1, shopKitCount - 1)
			forceRenderNext = true
			ComputerOS.Render(st)
		end,
		Parent = qtyRow,
	})
	makeLbl({
		Text = string.format("%d компл. (%d дет.)", shopKitCount, needSlots),
		Size = UDim2.new(1, -72, 0, 26),
		Position = UDim2.fromOffset(36, 0),
		Bg = Color3.new(1, 1, 1),
		Color = Color3.fromRGB(15, 23, 42),
		Font = UIKit.FontMono,
		TextSize = 11,
		AlignX = Enum.TextXAlignment.Center,
		Corner = 6,
		Parent = qtyRow,
	})
	makeBtn({
		Name = "BtnKitPlus",
		Text = "+",
		Size = UDim2.fromOffset(32, 26),
		Position = UDim2.fromScale(1, 0),
		AnchorPoint = Vector2.new(1, 0),
		Bg = Color3.new(1, 1, 1),
		Color = Color3.fromRGB(15, 23, 42),
		StrokeCol = Color3.fromRGB(203, 213, 225),
		Disabled = shopKitCount >= 4,
		OnClick = function()
			shopKitCount = math.min(4, shopKitCount + 1)
			forceRenderNext = true
			ComputerOS.Render(st)
		end,
		Parent = qtyRow,
	})

	local preRow = makeBox({ Size = UDim2.new(1, -4, 0, 24), Position = UDim2.fromOffset(0, 208), Trans = 1, Parent = kitScroll })
	local pl = UIKit.MakeList(preRow, 6, Enum.FillDirection.Horizontal)
	for qIdx, qN in ipairs({ 1, 2, 3, 4 }) do
		makeBtn({
			Name = "BtnKitPreset_" .. tostring(qN),
			Text = "×" .. tostring(qN),
			Size = UDim2.new(0.23, 0, 1, 0),
			Bg = if shopKitCount == qN then Color3.fromRGB(5, 150, 105) else Color3.new(1, 1, 1),
			Color = if shopKitCount == qN then Color3.new(1, 1, 1) else Color3.fromRGB(51, 65, 85),
			StrokeCol = Color3.fromRGB(203, 213, 225),
			TextSize = 11,
			LayoutOrder = qIdx,
			OnClick = function()
				shopKitCount = qN
				forceRenderNext = true
				ComputerOS.Render(st)
			end,
			Parent = preRow,
		})
	end

	local buyLabel = string.format("Купить %d компл. (%s)", shopKitCount, UIKit.FormatMoney(batchCost))
	if not batchSlotsOk then
		buyLabel = string.format("Мало места (%d/%d своб.)", freeSlots, needSlots)
	elseif not batchStockOk then
		buyLabel = "Мало товара на складе"
	elseif not batchCashOk then
		buyLabel = string.format("Нужно %s", UIKit.FormatMoney(batchCost))
	end
	makeBtn({
		Name = "BtnBuyKits",
		Text = buyLabel,
		Size = UDim2.new(1, -4, 0, 30),
		Position = UDim2.fromOffset(0, 238),
		Bg = if (batchSlotsOk and batchStockOk and batchCashOk) then UIKit.Theme.Primary else UIKit.Theme.Chrome,
		Color = if (batchSlotsOk and batchStockOk and batchCashOk) then UIKit.Theme.Text else UIKit.Theme.InkMuted,
		Disabled = not (batchSlotsOk and batchStockOk and batchCashOk),
		TextSize = 12,
		OnClick = function()
			invoke("BuyKits", { boardId = shopKitBoardId, count = shopKitCount, deliveryMode = shopDeliveryMode })
		end,
		Parent = kitScroll,
	})
	if missingOne > 0 and missingOne < perKitNeed and freeSlots >= missingOne then
		makeBtn({
			Name = "BtnBuyMissing",
			Text = string.format("Дополнить 1-й (+%d дет.)", missingOne),
			Size = UDim2.new(1, -4, 0, 26),
			Position = UDim2.fromOffset(0, 272),
			Bg = Color3.fromRGB(37, 99, 235),
			TextSize = 11,
			OnClick = function()
				invoke("BuyMissingKit", { boardId = shopKitBoardId, deliveryMode = shopDeliveryMode, targetKits = 1 })
			end,
			Parent = kitScroll,
		})
	end

	-- Right 64.5%: Category filter bar + 2-Column Clean White Product Catalog with Real 3D Thumbnails
	local filterBar = makeBox({
		Name = "ShopFilterBar",
		Size = UDim2.new(0.645, 0, 0, 26),
		Position = UDim2.fromScale(1, 0),
		AnchorPoint = Vector2.new(1, 0),
		Trans = 1,
		Parent = stage,
	})
	UIKit.MakeList(filterBar, 6, Enum.FillDirection.Horizontal)
	for fIdx, fSpec in ipairs({
		{ id = "All", label = "Все" },
		{ id = "Parts", label = "Детали" },
		{ id = "Boards", label = "Платы" },
		{ id = "Cases", label = "Корпуса" },
	}) do
		local isAct = (shopCategoryFilter == fSpec.id)
		makeBtn({
			Name = "BtnShopFilter_" .. fSpec.id,
			Text = fSpec.label,
			Size = UDim2.new(0.24, -2, 1, 0),
			Bg = if isAct then UIKit.Theme.Accent else UIKit.Theme.PaperAlt,
			Color = if isAct then UIKit.Theme.Text else UIKit.Theme.Ink,
			StrokeCol = UIKit.Theme.BorderPaper,
			TextSize = 11,
			LayoutOrder = fIdx,
			OnClick = function()
				shopCategoryFilter = fSpec.id
				forceRenderNext = true
				ComputerOS.Render(st)
			end,
			Parent = filterBar,
		})
	end

	local search=Instance.new("TextBox")
	search.Name="CatalogSearch";search.Size=UDim2.new(.645,0,0,28);search.Position=UDim2.new(1,0,0,32);search.AnchorPoint=Vector2.new(1,0)
	search.Text=siteView.search;search.ClearTextOnFocus=false;search.PlaceholderText="Поиск по названию или артикулу";search.TextSize=13;search.Font=UIKit.FontSans
	search.BackgroundColor3=UIKit.Theme.PaperAlt;search.TextColor3=UIKit.Theme.Ink;search.BorderSizePixel=0;search.Parent=stage
	UIKit.AddStroke(search,UIKit.Theme.BorderPaper,1,0)
	search.FocusLost:Connect(function()
		if siteView.search~=search.Text then siteView.search=search.Text;forceRenderNext=true;ComputerOS.Render(st) end
	end)
	local function fold(text)
		return string.lower(text):gsub(utf8.charpattern,function(c)
			local n=utf8.codepoint(c)
			return if n>=1040 and n<=1071 then utf8.char(n+32) elseif n==1025 then "ё" else c
		end)
	end
	local needle=fold(siteView.search)
	local catScroll = makeScrollPane({
		Name = "ShopCatalogScroll",
		Size = UDim2.new(0.645, 0, 1, -66),
		Position = UDim2.new(1, 0, 0, 66),
		Pad = 2,
		ListGap = 10,
		Parent = stage,
	})
	catScroll.AnchorPoint = Vector2.new(1, 0)

	local filteredItems: { string } = {}
	for _, itemId in ipairs(Components.Order) do
		local cfg = Components.List[itemId]
		if cfg and (not siteView.stockOnly or ((mktParts[itemId] or {}).Stock or 0)>0) and fold(itemId.." "..(cfg.Name or "")):find(needle,1,true) then
			local cat = cfg.Category or ""
			if shopCategoryFilter == "All"
				or (shopCategoryFilter == "Boards" and cat == "Платы")
				or (shopCategoryFilter == "Cases" and cat == "Корпуса")
				or (shopCategoryFilter == "Parts" and cat ~= "Платы" and cat ~= "Корпуса")
			then
				table.insert(filteredItems, itemId)
			end
		end
	end

	if #filteredItems==0 then makeLbl({Text="По этому запросу деталей нет",Color=Color3.fromRGB(58,76,83),Size=UDim2.new(1,0,0,36),Parent=catScroll}) end
	local pairRow: Frame? = nil
	for i, itemId in ipairs(filteredItems) do
		if i % 2 == 1 then
			pairRow = makeRow(catScroll, math.ceil(i / 2), 10)
		end
		local cfg = Components.List[itemId]
		local mp = mktParts[itemId] or {}
		local base = cfg.BasePrice or 1
		local shopBase = mp.ShopPrice or base
		local shopTotal = shopBase + checkFee
		local privPrice = mp.PrivatePrice or math.max(1, math.round(shopBase * 0.8))
		local stock = mp.Stock or 0

		local card = makeBox({
			Size = UDim2.new(0.49, 0, 0, 146),
			Bg = UIKit.Theme.PaperAlt,
			StrokeCol = UIKit.Theme.BorderPaper,
			Pad = 10,
			LayoutOrder = if i % 2 == 1 then 1 else 2,
			Parent = pairRow,
		})

		-- Top Product Visual + Spec
		local thumbUrl = PART_THUMBS[itemId] or PART_THUMBS.PCB_Powerbank
		makeThumbImg(card, thumbUrl, 74, UIKit.Theme.Paper, UIKit.Theme.BorderPaper, nil, itemId)

		local meta = makeBox({
			Size = UDim2.new(1, -84, 0, 74),
			Position = UDim2.fromOffset(84, 0),
			Trans = 1,
			Parent = card,
		})
		makeLbl({
			Text = cfg.Category or "Компонент",
			Size = UDim2.fromOffset(84, 18),
			Bg = Color3.fromRGB(241, 245, 249),
			Color = Color3.fromRGB(71, 85, 105),
			Font = UIKit.FontMono,
			TextSize = 10,
			AlignX = Enum.TextXAlignment.Center,
			Corner = 4,
			Parent = meta,
		})
		makeLbl({
			Text = string.format("Ост: %d", stock),
			Size = UDim2.fromOffset(58, 18),
			Position = UDim2.fromScale(1, 0),
			AnchorPoint = Vector2.new(1, 0),
			Bg = if stock <= 4 then Color3.fromRGB(254, 226, 226) else Color3.fromRGB(220, 252, 231),
			Color = if stock <= 4 then Color3.fromRGB(185, 28, 28) else Color3.fromRGB(21, 128, 61),
			Font = UIKit.FontMono,
			TextSize = 10,
			AlignX = Enum.TextXAlignment.Center,
			Corner = 4,
			Parent = meta,
		})
		makeLbl({
			Text = cfg.Name,
			Size = UDim2.new(1, 0, 0, 30),
			Position = UDim2.fromOffset(0, 22),
			Color = Color3.fromRGB(15, 23, 42),
			Font = Enum.Font.GothamBold,
			TextSize = 12,
			Parent = meta,
		})
		makeLbl({
			Text = "Мульт. тест: " .. (cfg.ExpectedMode or "V"),
			Size = UDim2.new(1, 0, 0, 16),
			Position = UDim2.fromOffset(0, 56),
			Color = Color3.fromRGB(100, 116, 139),
			Font = UIKit.FontMono,
			TextSize = 10,
			Parent = meta,
		})

		-- Bottom Buy CTAs
		local bRow = makeBox({ Size = UDim2.new(1, 0, 0, 32), Position = UDim2.fromScale(0, 1), AnchorPoint = Vector2.new(0, 1), Trans = 1, Parent = card })
		local shopOk = stock > 0 and (st.cash or 0) >= shopTotal and invCount < MAX_TRAY
		local privOk = (st.cash or 0) >= privPrice and invCount < MAX_TRAY
		makeBtn({
			Text = string.format("Купить: %s", UIKit.FormatMoney(shopTotal)),
			Size = UDim2.new(0.49, 0, 1, 0),
			Bg = if shopOk then UIKit.Theme.GreenDark else UIKit.Theme.Chrome,
			Color = if shopOk then UIKit.Theme.Text else UIKit.Theme.InkMuted,
			TextSize = 11,
			Disabled = not shopOk,
			OnClick = function() invoke("BuyComponent", { itemId = itemId, source = "Shop", deliveryMode = shopDeliveryMode }) end,
			Parent = bRow,
		})
		makeBtn({
			Text = string.format("С рук: %s (!)", UIKit.FormatMoney(privPrice)),
			Size = UDim2.new(0.49, 0, 1, 0),
			Position = UDim2.fromScale(1, 0),
			AnchorPoint = Vector2.new(1, 0),
			Bg = if privOk then UIKit.Theme.Chrome else UIKit.Theme.Paper,
			Color = if privOk then UIKit.Theme.Ink else UIKit.Theme.InkMuted,
			StrokeCol = UIKit.Theme.BorderPaper,
			TextSize = 11,
			Disabled = not privOk,
			OnClick = function() invoke("BuyComponent", { itemId = itemId, source = "Private", deliveryMode = "Mail" }) end,
			Parent = bRow,
		})
	end
end

local function renderMarketApp(body: Frame, st: { [string]: any })
	local devices = st.finishedDevices or {}
	local mult = (st.market and st.market.OrderPayoutMult) or 1.0

	makeWebChrome(
		body,
		"Market",
		"baraholka.tech/board",
		true,
		string.format("ГОТОВЫХ: %d", #devices),
		if #devices > 0 then Color3.fromRGB(237, 233, 254) else Color3.fromRGB(241, 245, 249),
		if #devices > 0 then Color3.fromRGB(109, 40, 217) else Color3.fromRGB(100, 116, 139)
	)

	local banner=makeBox({Name="SellerDesk",Size=UDim2.new(1,0,0,80),Position=UDim2.fromOffset(0,64),Bg=UIKit.Theme.Chrome,StrokeCol=UIKit.Theme.BorderPaper,Pad={12,4},Parent=body})
	makeLbl({Text="Барахолка : Кабинет продавца и доноры",Size=UDim2.new(1,0,0,29),Font=UIKit.FontBold,TextSize=19,Color=UIKit.Theme.Ink,Parent=banner})
	for i,label in {"Устройства","Комплектующие","Доноры","Мои объявления"} do
		local n=if i==1 then #devices elseif i==2 then #(st.inventory or {}) elseif i==3 then #(st.donorOffers or {}) else #(st.fleaListings or {})
		makeBtn({Name="SellerTab"..i,Text=label.."  "..n,Position=UDim2.new((i-1)/4,0,0,35),Size=UDim2.new(1/4,-4,0,29),TextSize=12,Bg=if siteView.sellerTab==label then UIKit.Theme.Accent else UIKit.Theme.PaperAlt,Color=if siteView.sellerTab==label then UIKit.Theme.Text else UIKit.Theme.Ink,StrokeCol=UIKit.Theme.BorderPaper,OnClick=function() siteView.sellerTab=label;forceRenderNext=true;ComputerOS.Render(st) end,Parent=banner})
	end
	local stage=makeBox({Size=UDim2.new(1,0,1,-144),Position=UDim2.fromOffset(0,144),Bg=UIKit.Theme.Paper,Pad=10,Parent=body})
	-- Left 43%: Finished Builds & Active Ads
	local leftScroll = makeScrollPane({
		Name = "MarketLeftScroll",
		Size = UDim2.fromScale(1,1),
		ListGap = 8,
		Parent = stage,
	})

	makeLbl({
		Text = string.format("МОИ ГОТОВЫЕ СБОРКИ (%d)", #devices),
		Size = UDim2.new(1, 0, 0, 18),
		Color = UIKit.Theme.InkMuted,
		Font = UIKit.FontBold,
		TextSize = 11,
		LayoutOrder = 1,
		Parent = leftScroll,
	})

	if #devices == 0 then
		local emptyBox = makeBox({
			Size = UDim2.new(1, 0, 0, 72),
			Bg = UIKit.Theme.PaperAlt,
			Corner = 0,
			StrokeCol = UIKit.Theme.BorderPaper,
			Pad = 10,
			LayoutOrder = 2,
			Parent = leftScroll,
		})
		makeLbl({
			Text = "Собранных устройств пока нет. После теста ЛБП [7] на верстаке, установки корпуса и 4 винтов [6] нажмите «Упаковать на склад».",
			Size = UDim2.fromScale(1, 1),
			Color = UIKit.Theme.InkMuted,
			TextSize = 11,
			Parent = emptyBox,
		})
	else
		for i, dev in ipairs(devices) do
			local value=(dev.estValue or 55)*mult
			local pay=math.max(1,math.round(value*.70))
			local dc = makeBox({
				Size = UDim2.new(1, 0, 0, 96),
				Bg = UIKit.Theme.PaperAlt,
				Corner = 0,
				StrokeCol = UIKit.Theme.GreenDark,
				Pad = 8,
				LayoutOrder = i + 1,
				Parent = leftScroll,
			})
			local devBoardCfg = Boards.List[dev.boardId or "Powerbank20k"]
			local devThumb = PART_THUMBS[(devBoardCfg and devBoardCfg.BoardComponentId) or "PCB_Powerbank"] or PART_THUMBS.PCB_Powerbank
			makeThumbImg(dc, devThumb, 52, UIKit.Theme.Paper, UIKit.Theme.BorderPaper)
			makeLbl({
				Text = dev.boardName or "Повербанк 20K",
				Size = UDim2.new(1, -140, 0, 18),
				Position = UDim2.fromOffset(60, 0),
				Color = UIKit.Theme.Ink,
				Font = UIKit.FontBold,
				TextSize = 12,
				Parent = dc,
			})
			makeLbl({
				Text = string.format("Качество: %s (%d/100)", dev.quality or "Good", dev.score or 85),
				Size = UDim2.new(1, -66, 0, 16),
				Position = UDim2.fromOffset(60, 20),
				Color = UIKit.Theme.InkMuted,
				TextSize = 11,
				Parent = dc,
			})
			makeLbl({
				Text = "+" .. UIKit.FormatMoney(pay),
				Size = UDim2.fromOffset(72, 22),
				Position = UDim2.fromScale(1, 0),
				AnchorPoint = Vector2.new(1, 0),
				Bg = UIKit.Theme.Chrome,
				Color = UIKit.Theme.GreenDark,
				Font = UIKit.FontBold,
				TextSize = 12,
				AlignX = Enum.TextXAlignment.Center,
				Corner = 0,
				Parent = dc,
			})
			makeBtn({
				Text = "Скупщику $"..pay,
				Size = UDim2.new(.49, 0, 0, 28),
				Position = UDim2.fromScale(0, 1),
				AnchorPoint = Vector2.new(0, 1),
				Bg = UIKit.Theme.GreenDark,
				TextSize = 11,
				OnClick = function() invoke("SellFinishedDevice", { deviceUid = dev.uid }) end,
				Parent = dc,
			})
			makeBtn({Text="Объявление $"..math.max(2,math.round(value*1.25)),Position=UDim2.fromScale(1,1),AnchorPoint=Vector2.new(1,1),Size=UDim2.new(.49,0,0,28),Bg=UIKit.Theme.Accent,TextSize=11,OnClick=function() invoke("SellFinishedDevice",{deviceUid=dev.uid,mode="List"}) end,Parent=dc})
		end
	end

	local listings = st.fleaListings or {}
	leftScroll.Visible=siteView.sellerTab=="Устройства"
	local listingsPane=makeScrollPane({Name="SellerListings",Size=UDim2.fromScale(1,1),ListGap=6,Parent=stage});listingsPane.Visible=siteView.sellerTab=="Мои объявления"
	local flBox = makeBox({
		Size = UDim2.new(1, 0, 0, 0),
		AutomaticSize = Enum.AutomaticSize.Y,
		Bg = UIKit.Theme.PaperAlt,
		Corner = 0,
		StrokeCol = UIKit.Theme.BorderPaper,
		Pad = 10,
		LayoutOrder = 1,
		Parent = listingsPane,
	})
	UIKit.MakeList(flBox, 4)
	makeLbl({ Text = string.format("Мои объявления в ожидании (%d)", #listings), Color = UIKit.Theme.Ink, Font = UIKit.FontBold, TextSize = 12, LayoutOrder = 1, Parent = flBox })
	for i, fl in ipairs(listings) do
		makeLbl({
			Text = string.format("• %s — цена %s", fl.name or fl.itemId, UIKit.FormatMoney(fl.askPrice)),
			Color = UIKit.Theme.GreenDark,
			TextSize = 11,
			LayoutOrder = i + 1,
			Parent = flBox,
		})
	end

	-- Donor Boards Catalog ("Доноры")
	local donorScroll = makeScrollPane({
		Name = "MarketDonorScroll",
		Size = UDim2.fromScale(1, 1),
		ListGap = 8,
		Parent = stage,
	})
	donorScroll.Visible = siteView.sellerTab == "Доноры"
	local donors = st.donorOffers or {}
	makeLbl({
		Text = string.format("ДОНОРСКИЕ ПЛАТЫ НА РАЗБОР (%d) · Выпаивайте редкие чипы оплёткой [5] на верстаке", #donors),
		Size = UDim2.new(1, 0, 0, 18),
		Color = UIKit.Theme.InkMuted,
		Font = UIKit.FontBold,
		TextSize = 11,
		LayoutOrder = 1,
		Parent = donorScroll,
	})
	if #donors == 0 then
		local emptyD = makeBox({ Size = UDim2.new(1, 0, 0, 56), Bg = UIKit.Theme.PaperAlt, Corner = 0, StrokeCol = UIKit.Theme.BorderPaper, Pad = 10, LayoutOrder = 2, Parent = donorScroll })
		makeLbl({ Text = "Свежие донорские платы появятся в ближайшей поставке барахолки.", Size = UDim2.fromScale(1, 1), Color = UIKit.Theme.InkMuted, TextSize = 11, Parent = emptyD })
	else
		for idx, offer in ipairs(donors) do
			local bCfg = Boards.List[offer.boardId or "Powerbank20k"]
			local dc = makeBox({
				Name = "DonorCard_" .. tostring(offer.id),
				Size = UDim2.new(1, 0, 0, 86),
				Bg = UIKit.Theme.PaperAlt,
				Corner = 0,
				StrokeCol = UIKit.Theme.BorderPaper,
				Pad = 8,
				LayoutOrder = idx + 1,
				Parent = donorScroll,
			})
			local dThumb = PART_THUMBS[(bCfg and bCfg.BoardComponentId) or "PCB_Powerbank"] or PART_THUMBS.PCB_Powerbank
			makeThumbImg(dc, dThumb, 52, UIKit.Theme.Paper, UIKit.Theme.BorderPaper)
			makeLbl({
				Text = "ДОНОР · " .. (offer.boardName or offer.boardId),
				Size = UDim2.new(1, -150, 0, 18),
				Position = UDim2.fromOffset(60, 0),
				Color = UIKit.Theme.Ink,
				Font = UIKit.FontBold,
				TextSize = 12,
				Parent = dc,
			})
			makeLbl({
				Text = offer.note or "Б/у плата на запчасти",
				Size = UDim2.new(1, -150, 0, 16),
				Position = UDim2.fromOffset(60, 20),
				Color = UIKit.Theme.InkMuted,
				TextSize = 11,
				Parent = dc,
			})
			makeLbl({
				Text = "Чипы: " .. (offer.highlights or "—"),
				Size = UDim2.new(1, -150, 0, 16),
				Position = UDim2.fromOffset(60, 40),
				Color = UIKit.Theme.Accent,
				Font = UIKit.FontMono,
				TextSize = 10,
				Parent = dc,
			})
			makeBtn({
				Name = "BuyDonor_" .. tostring(offer.boardId),
				Text = "Купить  $" .. tostring(offer.price),
				Size = UDim2.fromOffset(124, 32),
				Position = UDim2.new(1, 0, 0.5, 0),
				AnchorPoint = Vector2.new(1, 0.5),
				Bg = UIKit.Theme.Primary,
				TextSize = 11,
				OnClick = function() invoke("BuyDonorBoard", { offerId = offer.id }) end,
				Parent = dc,
			})
		end
	end

	-- Right 55.5%: Tray Inventory Components with 3D Thumbnails & Filter/Sort
	local rightScroll = makeScrollPane({
		Name = "MarketRightScroll",
		Size = UDim2.fromScale(1,1),
		Position = UDim2.fromScale(1, 0),
		ListGap = 8,
		Parent = stage,
	})
	rightScroll.AnchorPoint = Vector2.new(1, 0)
	rightScroll.Visible=siteView.sellerTab=="Комплектующие"

	makeLbl({
		Text = string.format("ДЕТАЛИ В ЛОТКЕ (%d)", #(st.inventory or {})),
		Size = UDim2.new(1, 0, 0, 18),
		Color = UIKit.Theme.InkMuted,
		Font = UIKit.FontBold,
		TextSize = 11,
		LayoutOrder = 1,
		Parent = rightScroll,
	})

	local filterBar = makeBox({ Size = UDim2.new(1, 0, 0, 28), Trans = 1, LayoutOrder = 2, Parent = rightScroll })
	UIKit.MakeList(filterBar, 6, Enum.FillDirection.Horizontal)
	for fIdx, fName in ipairs({ "Все", "Исправные", "Брак", "Цена ↓" }) do
		local activeF = (siteView.marketFilter == fName)
		makeBtn({
			Name = "MarketInvFilter_" .. fIdx,
			Text = fName,
			Size = UDim2.fromOffset(86, 24),
			Bg = if activeF then UIKit.Theme.Accent else UIKit.Theme.Chrome,
			Color = if activeF then UIKit.Theme.Text else UIKit.Theme.Ink,
			StrokeCol = UIKit.Theme.BorderPaper,
			TextSize = 11,
			LayoutOrder = fIdx,
			OnClick = function() siteView.marketFilter = fName; forceRenderNext = true; ComputerOS.Render(st) end,
			Parent = filterBar,
		})
	end

	local filteredInv = {}
	for _, part in ipairs(st.inventory or {}) do
		local bad = part.isRock or (part.inspected and part.defect ~= "None")
		if siteView.marketFilter == "Исправные" and bad then continue end
		if siteView.marketFilter == "Брак" and not bad then continue end
		table.insert(filteredInv, part)
	end
	if siteView.marketFilter == "Цена ↓" then
		table.sort(filteredInv, function(a, b)
			local ca = (Components.List[a.itemId] and Components.List[a.itemId].BasePrice) or 0
			local cb = (Components.List[b.itemId] and Components.List[b.itemId].BasePrice) or 0
			return ca > cb
		end)
	end

	for idx, part in ipairs(filteredInv) do
		local cfg = Components.List[part.itemId] or {}
		local c = makeBox({
			Size = UDim2.new(1, 0, 0, 82),
			Bg = UIKit.Theme.PaperAlt,
			Corner = 0,
			StrokeCol = if part.isRock or part.defect == "Full" then UIKit.Theme.Red else UIKit.Theme.BorderPaper,
			Pad = 8,
			LayoutOrder = idx + 3,
			Parent = rightScroll,
		})

		local thumbUrl = PART_THUMBS[part.itemId] or PART_THUMBS.PCB_Powerbank
		makeThumbImg(c, thumbUrl, 50, UIKit.Theme.Paper, UIKit.Theme.BorderPaper,nil,part.itemId)

		local readoutTxt = if part.isRock then "КАМЕНЬ / МУЛЯЖ!" elseif part.inspected then tostring(part.readout) else "Не проверено мульт."
		makeLbl({
			Text = string.format("%s (%s)", cfg.Name or part.itemId, part.source or "?"),
			Size = UDim2.new(1, -60, 0, 18),
			Position = UDim2.fromOffset(58, 0),
			Color = UIKit.Theme.Ink,
			Font = UIKit.FontBold,
			TextSize = 12,
			Wrap = false,
			Truncate = true,
			Parent = c,
		})
		makeLbl({
			Text = readoutTxt,
			Size = UDim2.new(1, -60, 0, 16),
			Position = UDim2.fromOffset(58, 18),
			Color = if part.isRock or part.defect == "Full" then UIKit.Theme.Red else UIKit.Theme.InkMuted,
			Font = UIKit.FontMono,
			TextSize = 11,
			Parent = c,
		})

		if not part.isRock then
			local mPrice = (st.market and st.market.Parts and st.market.Parts[part.itemId] and st.market.Parts[part.itemId].ShopPrice) or (cfg.BasePrice or 4)
			local quickPay = math.max(1, math.round(mPrice * 0.70))
			local markPay = math.max(2, math.round(mPrice * 1.25))
			makeBtn({
				Text = "Скупщику +" .. UIKit.FormatMoney(quickPay),
				Size = UDim2.new(0.42, 0, 0, 24),
				Position = UDim2.fromOffset(58, 40),
				Bg = UIKit.Theme.Chrome,
				Color = UIKit.Theme.Ink,
				StrokeCol = UIKit.Theme.BorderPaper,
				TextSize = 10,
				OnClick = function() invoke("SellFleaMarket", { partUid = part.uid, mode = "Quick" }) end,
				Parent = c,
			})
			makeBtn({
				Text = "Выставить +" .. UIKit.FormatMoney(markPay),
				Size = UDim2.new(0.42, 0, 0, 24),
				Position = UDim2.new(1, 0, 0, 40),
				AnchorPoint = Vector2.new(1, 0),
				Bg = UIKit.Theme.Accent,
				TextSize = 10,
				OnClick = function() invoke("SellFleaMarket", { partUid = part.uid, mode = "Markup" }) end,
				Parent = c,
			})
		end
	end
end

local function renderNewsApp(body: Frame, st: { [string]: any })
	local mkt = st.market or {}
	local mult = mkt.OrderPayoutMult or 1.0

	makeWebChrome(
		body,
		"News",
		"techpulse.daily/wire",
		true,
		string.format("ЗАКАЗЫ x%.2f", mult),
		Color3.fromRGB(254, 226, 226),
		Color3.fromRGB(185, 28, 28)
	)

	local stage = makeBox({
		Size = UDim2.new(1, 0, 1, -64),
		Position = UDim2.fromOffset(0, 64),
		Bg = Color3.fromRGB(250, 247, 240),
		Pad = 12,
		Parent = body,
	})

	-- Editorial Newspaper Masthead
	local mast = makeBox({
		Size = UDim2.new(1, 0, 0, 62),
		Bg = Color3.fromRGB(250, 247, 240),
		Parent = stage,
	})
	makeBox({ Size = UDim2.new(1, 0, 0, 2), Bg = Color3.fromRGB(28, 25, 23), Parent = mast })
	makeBox({ Size = UDim2.new(1, 0, 0, 2), Position = UDim2.fromScale(0, 1), Bg = Color3.fromRGB(28, 25, 23), Parent = mast })
	makeLbl({
		Text = "Рынок техники",
		Size = UDim2.fromOffset(108, 22),
		Position = UDim2.new(0, 0, 0.5, 0),
		AnchorPoint = Vector2.new(0, 0.5),
		Bg = Color3.fromRGB(220, 38, 38),
		Color = Color3.new(1, 1, 1),
		Font = Enum.Font.GothamBold,
		TextSize = 10,
		AlignX = Enum.TextXAlignment.Center,
		Corner = 3,
		Parent = mast,
	})
	makeLbl({
		Text = "TechPulse Daily",
		Size = UDim2.new(1, -260, 0, 28),
		Position = UDim2.new(0.5, 0, 0, 8),
		AnchorPoint = Vector2.new(0.5, 0),
		Color = Color3.fromRGB(28, 25, 23),
		Font = SERIF_FONT,
		TextSize = 22,
		AlignX = Enum.TextXAlignment.Center,
		Parent = mast,
	})
	makeLbl({
		Text = "Деловая хроника мастерских",
		Size = UDim2.new(1, -260, 0, 16),
		Position = UDim2.new(0.5, 0, 0, 38),
		AnchorPoint = Vector2.new(0.5, 0),
		Color = Color3.fromRGB(87, 83, 78),
		Font = UIKit.FontMono,
		TextSize = 10,
		AlignX = Enum.TextXAlignment.Center,
		Parent = mast,
	})
	makeLbl({
		Text = string.format("ИНДЕКС x%.2f", mult),
		Size = UDim2.fromOffset(104, 24),
		Position = UDim2.new(1, 0, 0.5, 0),
		AnchorPoint = Vector2.new(1, 0.5),
		Bg = Color3.fromRGB(28, 25, 23),
		Color = Color3.fromRGB(250, 204, 21),
		Font = UIKit.FontMono,
		TextSize = 11,
		AlignX = Enum.TextXAlignment.Center,
		Corner = 4,
		Parent = mast,
	})

	-- Two-Column Newspaper Sheet
	local sheet = makeBox({
		Size = UDim2.new(1, 0, 1, -74),
		Position = UDim2.fromOffset(0, 74),
		Trans = 1,
		Parent = stage,
	})

	-- Left Column (49%): Editorial Lead Article
	local lead = makeBox({
		Size = UDim2.new(0.49, 0, 1, 0),
		Bg = Color3.new(1, 1, 1),
		Corner = 4,
		StrokeCol = Color3.fromRGB(214, 211, 209),
		Pad = 14,
		Parent = sheet,
	})
	makeLbl({
		Text = "Главное за сегодня",
		Size = UDim2.new(1, 0, 0, 16),
		Color = Color3.fromRGB(220, 38, 38),
		Font = Enum.Font.GothamBold,
		TextSize = 10,
		Parent = lead,
	})
	makeLbl({
		Text = mkt.EventTitle or "Спокойный рынок",
		Size = UDim2.new(1, 0, 0, 56),
		Position = UDim2.fromOffset(0, 22),
		Color = Color3.fromRGB(28, 25, 23),
		Font = SERIF_FONT,
		TextSize = 19,
		Parent = lead,
	})
	makeBox({ Size = UDim2.new(1, 0, 0, 1), Position = UDim2.fromOffset(0, 84), Bg = Color3.fromRGB(231, 229, 228), Parent = lead })
	makeLbl({
		Text = mkt.EventDesc or "Цены поставщиков стабильны, контрактная биржа работает в штатном режиме.",
		Size = UDim2.new(1, 0, 0, 118),
		Position = UDim2.fromOffset(0, 92),
		Color = Color3.fromRGB(68, 64, 60),
		Font = Enum.Font.GothamMedium,
		TextSize = 12,
		AlignY = Enum.TextYAlignment.Top,
		Parent = lead,
	})

	-- Autonomous live countdown replacing manual skip button
	local autoBar = makeBox({
		Name = "NewsAutoCountdownBox",
		Size = UDim2.new(1, 0, 0, 44),
		Position = UDim2.fromOffset(0, 214),
		Bg = Color3.fromRGB(254, 242, 242),
		Corner = 6,
		StrokeCol = Color3.fromRGB(252, 165, 165),
		Pad = { 10, 4 },
		Parent = lead,
	})
	makeLbl({
		Name = "NewsNextTimer",
		Text = "Как изменился спрос на заказы",
		Size = UDim2.new(1, 0, 0, 18),
		Color = Color3.fromRGB(185, 28, 28),
		Font = UIKit.FontMono,
		TextSize = 12,
		Parent = autoBar,
	})

	makeLbl({
		Text = "Смотреть доступные контракты →",
		Size = UDim2.new(1, 0, 0, 14),
		Position = UDim2.fromOffset(0, 19),
		Color = Color3.fromRGB(120, 113, 108),
		TextSize = 10,
		Parent = autoBar,
	})

	local follow=Instance.new("TextButton");follow.Name="ReadContracts";follow.Size=UDim2.fromScale(1,1);follow.BackgroundTransparency=1;follow.Text="";follow.Parent=autoBar
	follow.Activated:Connect(function() siteView.channel="Площадка";openBrowserTab("Orders",true) end)
	-- Recent Autonomous Events History
	local histBox = makeBox({
		Size = UDim2.new(1, 0, 1, -268),
		Position = UDim2.fromOffset(0, 266),
		Bg = Color3.fromRGB(250, 247, 240),
		Corner = 6,
		StrokeCol = Color3.fromRGB(231, 229, 228),
		Pad = 8,
		Parent = lead,
	})
	UIKit.MakeList(histBox, 4)
	makeLbl({ Text = "ЛЕНТА ПРОШЕДШИХ СОБЫТИЙ", Color = Color3.fromRGB(87, 83, 78), Font = UIKit.FontMono, TextSize = 10, LayoutOrder = 1, Parent = histBox })
	local evHist = mkt.EventHistory or {}
	if #evHist == 0 then
		makeLbl({ Text = "• Новых записей пока не зафиксировано", Color = Color3.fromRGB(120, 113, 108), TextSize = 11, LayoutOrder = 2, Parent = histBox })
	else
		for hIdx, hItem in ipairs(evHist) do
			if hIdx <= 3 then
				local titleStr = if type(hItem) == "table" then (hItem.title or hItem.Title or "Событие") else tostring(hItem)
				makeLbl({ Text = "• " .. titleStr, Color = Color3.fromRGB(68, 64, 60), TextSize = 11, LayoutOrder = hIdx + 1, Parent = histBox })
			end
		end
	end

	-- Right Column (49.5%): Scrollable Quote Ledger Table (supports all 10 components)
	local tbl = makeBox({
		Size = UDim2.new(0.495, 0, 1, 0),
		Position = UDim2.fromScale(1, 0),
		AnchorPoint = Vector2.new(1, 0),
		Bg = Color3.new(1, 1, 1),
		Corner = 4,
		StrokeCol = Color3.fromRGB(214, 211, 209),
		Pad = 12,
		Parent = sheet,
	})
	makeLbl({
		Text = "Цены поставщиков · открыть товар",
		Size = UDim2.new(1, 0, 0, 18),
		Color = Color3.fromRGB(28, 25, 23),
		Font = Enum.Font.GothamBold,
		TextSize = 12,
		Parent = tbl,
	})
	local th = makeBox({
		Size = UDim2.new(1, 0, 0, 22),
		Position = UDim2.fromOffset(0, 24),
		Bg = Color3.fromRGB(28, 25, 23),
		Pad = { 8, 2 },
		Parent = tbl,
	})
	makeLbl({ Text = "ДЕТАЛЬ", Size = UDim2.new(0.36, 0, 1, 0), Color = Color3.fromRGB(250, 247, 240), Font = UIKit.FontMono, TextSize = 10, Parent = th })
	makeLbl({ Text = "ЦЕНА", Size = UDim2.new(0.18, 0, 1, 0), Position = UDim2.fromScale(0.36, 0), Color = Color3.fromRGB(250, 247, 240), Font = UIKit.FontMono, TextSize = 10, Parent = th })
	makeLbl({ Text = "ДЕЛЬТА", Size = UDim2.new(0.28, 0, 1, 0), Position = UDim2.fromScale(0.54, 0), Color = Color3.fromRGB(250, 247, 240), Font = UIKit.FontMono, TextSize = 10, Parent = th })
	makeLbl({ Text = "СКЛАД", Size = UDim2.new(0.18, 0, 1, 0), Position = UDim2.fromScale(0.82, 0), Color = Color3.fromRGB(250, 247, 240), Font = UIKit.FontMono, TextSize = 10, AlignX = Enum.TextXAlignment.Right, Parent = th })

	local quoteScroll = makeScrollPane({
		Name = "NewsQuotesScroll",
		Size = UDim2.new(1, 0, 1, -50),
		Position = UDim2.fromOffset(0, 50),
		ListGap = 4,
		BarCol = Color3.fromRGB(168, 162, 158),
		Parent = tbl,
	})

	local parts = mkt.Parts or {}
	for i, itemId in ipairs(Components.Order) do
		local cfg = Components.List[itemId]
		local mp = parts[itemId] or {}
		local base = cfg.BasePrice or 1
		local shop = mp.ShopPrice or base
		local pct = math.round(((shop - base) / base) * 100)
		local tr = makeBox({
			Size = UDim2.new(1, 0, 0, 38),
			Bg = if i % 2 == 1 then Color3.fromRGB(250, 247, 240) else Color3.new(1, 1, 1),
			StrokeCol = Color3.fromRGB(231, 229, 228),
			Pad = { 8, 3 },
			LayoutOrder = i,
			Parent = quoteScroll,
		})
		makeBtn({Text=cfg.ShortName,Size=UDim2.new(.36,-2,1,0),Bg=Color3.fromRGB(232,227,214),Color=Color3.fromRGB(59,50,35),TextSize=12,OnClick=function() siteView.search=itemId;siteView.stockOnly=false;shopCategoryFilter="All";openBrowserTab("Shop",true) end,Parent=tr})
		makeLbl({ Text = UIKit.FormatMoney(shop), Size = UDim2.new(0.18, 0, 1, 0), Position = UDim2.fromScale(0.36, 0), Color = Color3.fromRGB(28, 25, 23), Font = UIKit.FontMono, TextSize = 11, Parent = tr })

		local dCol = if pct > 5 then Color3.fromRGB(185, 28, 28) elseif pct < -5 then Color3.fromRGB(4, 120, 87) else Color3.fromRGB(120, 113, 108)
		makeLbl({
			Text = string.format("%s%d%%", if pct > 0 then "+" else "", pct),
			Size = UDim2.new(0.26, 0, 0, 14),
			Position = UDim2.new(0.54, 0, 0, 2),
			Color = dCol,
			Font = UIKit.FontMono,
			TextSize = 10,
			Parent = tr,
		})
		local barTrack = makeBox({
			Size = UDim2.new(0.24, 0, 0, 5),
			Position = UDim2.new(0.54, 0, 0, 21),
			Bg = Color3.fromRGB(231, 229, 228),
			Corner = 3,
			Parent = tr,
		})
		makeBox({
			Size = UDim2.fromScale(math.clamp(math.abs(pct) / 50 + 0.15, 0.15, 1), 1),
			Bg = dCol,
			Corner = 3,
			Parent = barTrack,
		})
		makeLbl({
			Text = string.format("%d шт.", mp.Stock or 0),
			Size = UDim2.new(0.18, 0, 1, 0),
			Position = UDim2.fromScale(0.82, 0),
			Font = UIKit.FontMono,
			TextSize = 11,
			Color = Color3.fromRGB(68, 64, 60),
			AlignX = Enum.TextXAlignment.Right,
			Parent = tr,
		})
	end
end

local function renderToolsApp(body,st)
	local term=makeBox({Name="BreakerConsole",Bg=Color3.fromRGB(18,24,27),Pad=16,Parent=body})
	local fg=Color3.fromRGB(192,219,205)
	local power=st.powerLimitKw or 4
	makeLbl({Text="Foundry Shell    /    garage.power",Font=Enum.Font.Code,Color=fg,TextSize=17,Size=UDim2.new(1,0,0,30),Parent=term})
	local log=makeScrollPane({Name="Output",Bg=Color3.fromRGB(18,24,27),Position=UDim2.fromOffset(0,40),Size=UDim2.new(1,0,1,-133),ListGap=5,Parent=term})
	local help="status     параметры щитка\nupgrade    усилить ввод за $140\nlease      усилить ввод за $60, аренда +$15\nthermal    купить тепловизор FLIR ($240)\nhelp       список команд"
	local function output(value,order)
		makeLbl({Text=value,Font=Enum.Font.Code,Color=fg,TextSize=15,Size=UDim2.new(1,-8,0,0),AutomaticSize=Enum.AutomaticSize.Y,LayoutOrder=order,Parent=log})
	end
	local hasTherm=st.ownedEquipment and st.ownedEquipment.ThermalCam==true
	output(string.format("Лимит %.1f / 15 кВт    Аренда $%d    Тепловизор: %s",power,st.rentAmount or 0,if hasTherm then "Готов [T]" else "Нет ($240)"),0)
	output(help,1)
	siteView.history=siteView.history or {}
	for i,line in siteView.history do output(line,i+1) end
	local input=Instance.new("TextBox");input.Name="Command";input.ClearTextOnFocus=false;input.PlaceholderText="Введите команду";input.Text=siteView.draft or "";input.TextColor3=fg;input.Font=Enum.Font.Code;input.TextSize=16;input.BackgroundColor3=Color3.fromRGB(30,43,45);input.Size=UDim2.new(1,-116,0,34);input.Position=UDim2.new(0,0,1,-82);input.Parent=term
	input:GetPropertyChangedSignal("Text"):Connect(function() siteView.draft=input.Text end)
	local function execute(raw)
		local cmd=string.lower(raw:match("^%s*(.-)%s*$"))
		if cmd=="" then return end
		local message
		if cmd=="status" then message=string.format("Ввод %.1f кВт. На счёте $%d.",power,st.cash or 0)
		elseif cmd=="help" then message=help
		elseif cmd=="thermal" then
			local res=invoke("BuyEquipment",{equipId="ThermalCam"})
			message=res and res.message or "Команда не завершена"
		elseif cmd=="upgrade" or cmd=="lease" then
			local res=invoke("UpgradePower",{byLandlord=cmd=="lease"})
			message=res and res.message or "Команда не завершена"
		else message="Неизвестная команда. Введите help." end
		table.insert(siteView.history,"> "..cmd.."\n"..message)
		if #siteView.history>8 then table.remove(siteView.history,1) end
		siteView.draft="";forceRenderNext=true;ComputerOS.Render(getState())
	end
	input.FocusLost:Connect(function(enter) if enter then execute(input.Text) end end)
	makeBtn({Text="Выполнить",Position=UDim2.new(1,-108,1,-82),Size=UDim2.fromOffset(108,34),OnClick=function() execute(input.Text) end,Parent=term})
	for i,cmd in {"status","upgrade","thermal","help"} do
		makeBtn({Text=cmd,Font=Enum.Font.Code,Size=UDim2.new(.24,0,0,29),Position=UDim2.new((i-1)*.25,0,1,-37),Bg=Color3.fromRGB(44,66,62),OnClick=function() input.Text=cmd end,Parent=term})
	end
	task.defer(function() if log.Parent then log.CanvasPosition=Vector2.new(0,log.AbsoluteCanvasSize.Y) end end)
end

local function renderMailApp(body: Frame, st: { [string]: any })
	local alertCount = (if st.pendingComplaint then 1 else 0) + (if (st.rentDue or 0) > 0 then 1 else 0)

	makeWebChrome(body,"Mail","mail.foundry.local/inbox",true,string.format("Важные · %d",alertCount))
	local mast=makeBox({Size=UDim2.new(1,0,0,44),Position=UDim2.fromOffset(0,64),Bg=UIKit.Theme.Chrome,StrokeCol=UIKit.Theme.BorderPaper,Pad={14,4},Parent=body})
	makeLbl({Text="Foundry Mail : Входящие",Font=UIKit.FontBold,TextSize=18,Color=UIKit.Theme.Ink,Size=UDim2.fromScale(1,1),Parent=mast})
	local stage=makeBox({Size=UDim2.new(1,0,1,-108),Position=UDim2.fromOffset(0,108),Bg=UIKit.Theme.Paper,Parent=body})
	-- Left 31%: Folder Navigation + Lease Billing Widget
	local side = makeBox({
		Size = UDim2.new(0.31, 0, 1, 0),
		Bg = Color3.fromRGB(248, 250, 252),
		StrokeCol = Color3.fromRGB(203, 213, 225),
		Pad = 10,
		Parent = stage,
	})
	makeLbl({ Text = "ПАПКИ ПОЧТЫ", Size = UDim2.new(1, 0, 0, 16), Color = Color3.fromRGB(100, 116, 139), Font = UIKit.FontMono, TextSize = 10, Parent = side })

	local folders = {
		{ id = "All", title = "Входящие (все)" },
		{ id = "Urgent", title = string.format("Важные (%d)", alertCount) },
		{ id = "Reviews", title = string.format("Отзывы (%d)", #(st.reviews or {})) },
	}
	for i, f in ipairs(folders) do
		local isCur = (mailFilter == f.id)
		makeBtn({
			Text = "  " .. f.title,
			Size = UDim2.new(1, 0, 0, 30),
			Position = UDim2.fromOffset(0, 22 + (i - 1) * 35),
			Bg = if isCur then Color3.fromRGB(219, 234, 254) else Color3.fromRGB(248, 250, 252),
			Color = if isCur then Color3.fromRGB(29, 78, 216) else Color3.fromRGB(51, 65, 85),
			AlignX = Enum.TextXAlignment.Left,
			TextSize = 12,
			OnClick = function()
				mailFilter = f.id
				forceRenderNext = true
				ComputerOS.Render(st)
			end,
			Parent = side,
		})
	end

	-- Billing & Reset Widget
	local lease = makeBox({
		Size = UDim2.new(1, 0, 0, 222),
		Position = UDim2.fromScale(0, 1),
		AnchorPoint = Vector2.new(0, 1),
		Bg = Color3.new(1, 1, 1),
		Corner = 8,
		StrokeCol = Color3.fromRGB(203, 213, 225),
		Pad = 10,
		Parent = side,
	})
	makeLbl({ Text = "БИЛЛИНГ АРЕНДЫ", Size = UDim2.new(1, 0, 0, 16), Color = Color3.fromRGB(37, 99, 235), Font = UIKit.FontMono, TextSize = 10, Parent = lease })
	makeLbl({
		Text = string.format("Ставка: %s\nДолг: %s\nЗаказов: %d", UIKit.FormatMoney(st.rentAmount), UIKit.FormatMoney(st.rentDue), st.completedOrders or 0),
		Size = UDim2.new(1, 0, 0, 46),
		Position = UDim2.fromOffset(0, 18),
		Color = Color3.fromRGB(15, 23, 42),
		Font = UIKit.FontMono,
		TextSize = 11,
		Parent = lease,
	})
	local rentLeft = math.max(0, (st.nextRentAt or 0) - (os.time() + serverTimeOffset))
	local nextRentLbl = makeLbl({
		Name = "MailNextRentTimer",
		Text = "До счёта: " .. formatSeconds(rentLeft),
		Size = UDim2.new(1, 0, 0, 16),
		Position = UDim2.fromOffset(0, 66),
		Color = Color3.fromRGB(37, 99, 235),
		Font = UIKit.FontMono,
		TextSize = 11,
		Parent = lease,
	})
	registerLiveTimer(nextRentLbl, st.nextRentAt or 0, "До счёта: ", "", Color3.fromRGB(37, 99, 235), Color3.fromRGB(220, 38, 38))
	local canPay = (st.rentDue or 0) > 0 and (st.cash or 0) >= (st.rentDue or 0)
	local autoPayOn = st.autoPayRent == true
	makeBtn({
		Text = if (st.rentDue or 0) > 0 then ("Оплатить " .. UIKit.FormatMoney(st.rentDue)) else "Долга нет",
		Size = UDim2.new(1, 0, 0, 28),
		Position = UDim2.fromOffset(0, 92),
		Bg = if canPay then Color3.fromRGB(5, 150, 105) else Color3.fromRGB(226, 232, 240),
		Color = if canPay then Color3.new(1, 1, 1) else Color3.fromRGB(148, 163, 184),
		Disabled = not canPay,
		TextSize = 11,
		OnClick = function() invoke("PayRent") end,
		Parent = lease,
	})
	makeBtn({
		Text = if autoPayOn then "Автоплатёж: ВКЛ" else "Автоплатёж: ВЫКЛ",
		Size = UDim2.new(1, 0, 0, 28),
		Position = UDim2.fromOffset(0, 126),
		Bg = if autoPayOn then Color3.fromRGB(43, 91, 132) else Color3.fromRGB(226, 232, 240),
		Color = if autoPayOn then Color3.new(1, 1, 1) else Color3.fromRGB(51, 65, 85),
		TextSize = 11,
		OnClick = function() invoke("ToggleAutoPayRent", { enabled = not autoPayOn }) end,
		Parent = lease,
	})
	makeBtn({
		Text = if confirmReset then "Точно сбросить слот?" else "Сбросить слот",
		Size = UDim2.new(1, 0, 0, 28),
		Position = UDim2.fromOffset(0, 160),
		Bg = if confirmReset then Color3.fromRGB(220, 38, 38) else Color3.fromRGB(241, 245, 249),
		Color = if confirmReset then Color3.new(1, 1, 1) else Color3.fromRGB(185, 28, 28),
		StrokeCol = Color3.fromRGB(252, 165, 165),
		TextSize = 11,
		OnClick = function()
			if not confirmReset then
				confirmReset = true
				forceRenderNext = true
				ComputerOS.Render(st)
			else
				confirmReset = false
				ComputerOS.Close()
				if onReturnMenuCallback then onReturnMenuCallback("ResetSave") end
			end
		end,
		Parent = lease,
	})

	-- Right 69%: Light Paper Email Stream
	local mailScroll = makeScrollPane({
		Name = "MailInboxScroll",
		Size = UDim2.new(0.69, 0, 1, 0),
		Position = UDim2.fromScale(1, 0),
		Pad = 12,
		ListGap = 10,
		Parent = stage,
	})
	mailScroll.AnchorPoint = Vector2.new(1, 0)

	local shown = 0
	if mailFilter=="All" then
		for _,o in st.availableOrders or {} do
			if o.isDirect then
				shown+=1
				makeBtn({Text=o.clientName.."   ·   "..o.boardName.."   ·   "..UIKit.FormatMoney(o.reward),Size=UDim2.new(1,0,0,42),LayoutOrder=shown,Bg=Color3.fromRGB(225,239,237),Color=Color3.fromRGB(26,71,64),TextSize=12,OnClick=function()
					selectedOrderId=o.id;siteView.channel="Личные";forceRenderNext=true;ComputerOS.FocusOrOpenApp("Orders")
				end,Parent=mailScroll})
			end
		end
	end
	if mailFilter ~= "Reviews" and st.pendingComplaint then
		shown += 1
		local comp = st.pendingComplaint
		local c = makeBox({
			Size = UDim2.new(1, 0, 0, 118),
			Bg = Color3.fromRGB(254, 242, 242),
			Corner = 8,
			StrokeCol = Color3.fromRGB(252, 165, 165),
			Pad = 12,
			LayoutOrder = shown,
			Parent = mailScroll,
		})
		makeLbl({ Text = "ПРЕТЕНЗИЯ • " .. (comp.clientName or "Клиент"), Size = UDim2.new(1, 0, 0, 18), Color = Color3.fromRGB(185, 28, 28), Font = Enum.Font.GothamBold, TextSize = 12, Parent = c })
		makeLbl({ Text = string.format("Возврат по качеству: %s", comp.reason or ""), Size = UDim2.new(1, 0, 0, 38), Position = UDim2.fromOffset(0, 22), Color = Color3.fromRGB(127, 29, 29), TextSize = 12, Parent = c })
		local bRow = makeBox({ Size = UDim2.new(1, 0, 0, 28), Position = UDim2.fromScale(0, 1), AnchorPoint = Vector2.new(0, 1), Trans = 1, Parent = c })
		local bl = UIKit.MakeList(bRow, 8, Enum.FillDirection.Horizontal)
		makeBtn({ Text = "Переделать", Size = UDim2.fromOffset(122, 28), Bg = Color3.fromRGB(37, 99, 235), LayoutOrder = 1, OnClick = function() invoke("ResolveComplaint", { choice = "rework" }) end, Parent = bRow })
		makeBtn({ Text = "Скидка 35%", Size = UDim2.fromOffset(115, 28), Bg = Color3.fromRGB(245, 158, 11), Color = Color3.fromRGB(28, 25, 23), LayoutOrder = 2, OnClick = function() invoke("ResolveComplaint", { choice = "discount" }) end, Parent = bRow })
		makeBtn({ Text = "Отказать (1★)", Size = UDim2.fromOffset(120, 28), Bg = Color3.fromRGB(220, 38, 38), LayoutOrder = 3, OnClick = function() invoke("ResolveComplaint", { choice = "refuse" }) end, Parent = bRow })
	end

	if mailFilter == "All" and st.lastRentChange then
		shown += 1
		local rc = st.lastRentChange
		local c = makeBox({
			Size = UDim2.new(1, 0, 0, 58),
			Bg = Color3.fromRGB(248, 250, 252),
			Corner = 8,
			StrokeCol = Color3.fromRGB(203, 213, 225),
			Pad = 10,
			LayoutOrder = shown,
			Parent = mailScroll,
		})
		makeLbl({ Text = "АРЕНДОДАТЕЛЬ · ИЗМЕНЕНИЕ СТАВКИ", Size = UDim2.new(1, 0, 0, 16), Color = Color3.fromRGB(71, 85, 105), Font = Enum.Font.GothamBold, TextSize = 11, Parent = c })
		makeLbl({ Text = string.format("Аренда автоматически обновлена: %s → %s / цикл", UIKit.FormatMoney(rc.oldAmount), UIKit.FormatMoney(rc.newAmount)), Size = UDim2.new(1, 0, 0, 20), Position = UDim2.fromOffset(0, 20), Color = Color3.fromRGB(30, 41, 59), TextSize = 12, Parent = c })
	end

	if mailFilter ~= "Urgent" then
		for _, rev in ipairs(st.reviews or {}) do
			shown += 1
			local c = makeBox({
				Size = UDim2.new(1, 0, 0, 0),
				AutomaticSize = Enum.AutomaticSize.Y,
				Bg = Color3.new(1, 1, 1),
				Corner = 8,
				StrokeCol = Color3.fromRGB(203, 213, 225),
				Pad = 12,
				LayoutOrder = shown,
				Parent = mailScroll,
			})
			UIKit.MakeList(c, 5)
			local hr = makeRow(c, 1, 8)
			makeLbl({
				Text = string.rep("★", math.clamp(rev.stars or 4, 1, 5)),
				Size = UDim2.fromOffset(72, 20),
				Bg = Color3.fromRGB(254, 243, 199),
				Color = Color3.fromRGB(180, 83, 9),
				Font = Enum.Font.GothamBold,
				TextSize = 12,
				AlignX = Enum.TextXAlignment.Center,
				Corner = 4,
				LayoutOrder = 1,
				Parent = hr,
			})
			makeLbl({ Text = (rev.author or "Клиент") .. " — Отзыв о выполненном контракте", Size = UDim2.new(1, -84, 0, 20), Color = Color3.fromRGB(15, 23, 42), Font = Enum.Font.GothamBold, TextSize = 12, LayoutOrder = 2, Parent = hr })
			makeLbl({ Text = string.format("«%s»", rev.text or ""), AutomaticSize = Enum.AutomaticSize.Y, Color = Color3.fromRGB(71, 85, 105), TextSize = 12, LayoutOrder = 2, Parent = c })
			if rev.canRescue and not rev.rescued then
				local resRow = makeRow(c, 3, 6)
				local refundCost = math.max(10, math.round((rev.orderReward or 60) * 0.30))
				makeBtn({
					Text = string.format("Спасти (возврат $%d → 3★)", refundCost),
					Size = UDim2.fromOffset(200, 26),
					Bg = UIKit.Theme.Amber,
					Color = UIKit.Theme.Ink,
					TextSize = 11,
					LayoutOrder = 1,
					OnClick = function() invoke("RescueReview", { reviewId = rev.id, mode = "refund" }) end,
					Parent = resRow,
				})
				makeBtn({
					Text = "Бесплатный ремонт ($15 → 4★)",
					Size = UDim2.fromOffset(210, 26),
					Bg = UIKit.Theme.GreenDark,
					TextSize = 11,
					LayoutOrder = 2,
					OnClick = function() invoke("RescueReview", { reviewId = rev.id, mode = "repair" }) end,
					Parent = resRow,
				})
			end
		end
	end

	if shown == 0 then
		makeLbl({ Text = "В выбранной папке писем пока нет", Size = UDim2.new(1, 0, 0, 48), Color = Color3.fromRGB(100, 116, 139), AlignX = Enum.TextXAlignment.Center, Parent = mailScroll })
	end
end

local function renderManualApp(body,st)
	local page=makeScrollPane({Name="ManualDocScroll",Size=UDim2.new(1,0,1,-24),Bg=Color3.fromRGB(251,250,244),Pad=20,ListGap=13,Parent=body})
	local chapters={
		{"Справочник мастерской","Работа с заказами, сборкой и оборудованием"},
		{"1. Рабочий стол","В браузере откройте новую вкладку и выберите сайт. На бирже принимают заказы, в магазине покупают детали. Личные предложения клиентов приходят в почту."},
		{"2. Сборка","Возьмите плату в лотке и нажмите на свободное место синего коврика. Выберите деталь и нажмите на её гнездо. WASD перемещает камеру, R поворачивает деталь."},
		{"3. Диагностика и пайка","[2] Мультиметр измеряет деталь или контакт. Сравните замер с нормой. [3] Флюс расширяет окно пайки. Удерживайте [4] паяльник до зелёной зоны. [5] Оплётка удаляет припой. [7] ЛБП проверяет готовую плату."},
		{"4. Освобождение верстака","Ремонт требует места для устройства клиента. Завершите текущую сборку, проверьте плату, наденьте корпус и затяните винты [6]. Затем сдайте заказ или упакуйте изделие на склад."},
		{"5. Инструменты и питание","Красная тумба справа от верстака хранит инструменты. Подойдите и выберите, каким прибором работать. Для изменения лимита электропитания откройте терминал на ПК и введите help."},
		{"6. Продажа","Готовую сборку можно сдать по контракту, продать скупщику сразу или выставить на маркетплейсе и дождаться покупателя."}
	}
	for i,c in chapters do
		makeLbl({Text=c[1],Size=UDim2.new(1,-10,0,24),LayoutOrder=i*2,Font=Enum.Font.Code,TextSize=18,Parent=page})
		makeLbl({Text=c[2],Size=UDim2.new(1,-10,0,0),AutomaticSize=Enum.AutomaticSize.Y,LayoutOrder=i*2+1,Font=Enum.Font.Code,TextSize=15,Color=Color3.fromRGB(49,55,56),Parent=page})
	end
	makeLbl({Text="Справочник.txt    |    Только чтение    |    UTF-8",Position=UDim2.new(0,0,1,-24),Size=UDim2.new(1,0,0,24),PadX=9,Bg=Color3.fromRGB(225,229,227),Font=Enum.Font.Code,TextSize=12,Parent=body})
end

-- =========================================================================
-- WINDOW MANAGER & TASKBAR
-- =========================================================================
local function resolvePCPlate(): BasePart?
	if pcPlateRef and pcPlateRef:IsDescendantOf(require(script.Parent.WorkshopContext).Get()) then
		return pcPlateRef
	end
	if pcPlateRef and pcPlateRef.Parent then
  local old=pcPlateRef:FindFirstChild("PCMainScreenGui");if old then old.Enabled=true end
 end
 local ws = require(script.Parent.WorkshopContext).Get()
 local orderPC = ws and ws:FindFirstChild("OrderPC")
 local plate = orderPC and orderPC:FindFirstChild("PCMainScreenPlate")
	if plate and plate:IsA("BasePart") then
		pcPlateRef = plate
		plate.CanQuery = true
		return plate
	end
	return nil
end

local function setCharacterHidden(hide: boolean)
	local plr = Players.LocalPlayer
	local char = plr and plr.Character
	if hide then
		table.clear(savedTransparencies)
		if char then
			for _, d in ipairs(char:GetDescendants()) do
				if d:IsA("BasePart") then
					savedTransparencies[d] = { trans = d.LocalTransparencyModifier, query = d.CanQuery }
					d.LocalTransparencyModifier = 1
					d.CanQuery = false
				elseif d:IsA("Decal") then
					d.Transparency = 1
				end
			end
		end
	else
		for part, orig in pairs(savedTransparencies) do
			if part and part.Parent then
				part.LocalTransparencyModifier = orig.trans
				part.CanQuery = orig.query
			end
		end
		table.clear(savedTransparencies)
		if char then
			for _, d in ipairs(char:GetDescendants()) do
				if d:IsA("Decal") then
					d.Transparency = 0
				end
			end
		end
	end
end

local function applyDisplayMode()
	if not monitorScreen then
		return
	end
	local plate = resolvePCPlate()
	if osSurfaceGui and plate then
		osSurfaceGui.Adornee = plate
	end
	local staticGui = plate and plate:FindFirstChild("PCMainScreenGui")
	if staticGui and staticGui:IsA("SurfaceGui") then
		staticGui.Enabled = not (isOpen or isPoweredOn)
	end

	if isFullscreen then
		if monitorBezel then
			monitorScreen.Parent = monitorBezel
		end
		if osSurfaceGui then
			osSurfaceGui.Enabled = false
			osSurfaceGui.Active = false
		end
		if osFullGui then
			osFullGui.Enabled = isOpen and not StationMotion.Entering()
		end
		if seatedHudGui then
			seatedHudGui.Enabled = false
		end
	else
		if osSurfaceGui then
			monitorScreen.Parent = osSurfaceGui
			osSurfaceGui.Enabled = (isOpen or isPoweredOn)
			osSurfaceGui.Active = isOpen
		end
		if osFullGui then
			osFullGui.Enabled = false
		end
		if seatedHudGui then
			seatedHudGui.Enabled = isOpen
		end
	end

	if fullscreenBtn then
		fullscreenBtn.Text = if isFullscreen then "3D-вид [F]" else "Во весь экран [F]"
		fullscreenBtn.BackgroundColor3 = if isFullscreen then UIKit.Theme.Accent else UIKit.Theme.Card
	end
end

local function getPointerDesktopCoords(): Vector2
	if not isFullscreen and desktopArea then
		local plate = resolvePCPlate()
		local cam = Workspace.CurrentCamera
		if plate and cam then
			local m = UserInputService:GetMouseLocation()
			local ray = cam:ViewportPointToRay(m.X, m.Y)
			local normal = plate.CFrame.LookVector
			local denom = ray.Direction:Dot(normal)
			if math.abs(denom) > 1e-4 then
				local t = (plate.Position - ray.Origin):Dot(normal) / denom
				if t > 0 then
					local hitWorld = ray.Origin + ray.Direction * t
					local lp = plate.CFrame:PointToObjectSpace(hitWorld)
					local u = math.clamp(0.5 - (lp.X / plate.Size.X), 0, 1)
					local v = math.clamp(0.5 - (lp.Y / plate.Size.Y), 0, 1)
					return Vector2.new(u * CANVAS_W, v * CANVAS_H)
				end
			end
		end
	end
	local loc = UserInputService:GetMouseLocation()
	if isFullscreen and osFullGui then
		return loc + osFullGui.AbsolutePosition
	end
	return loc
end

local function getTopWindowAtPointer(ptr: Vector2): string?
	local bestId: string? = nil
	local bestZ = -1
	for id, w in pairs(openWindows) do
		if w.frame and w.frame.Visible and not w.minimized then
			local ap = w.frame.AbsolutePosition
			local fs = w.frame.AbsoluteSize
			if ptr.X >= ap.X and ptr.X <= ap.X + fs.X and ptr.Y >= ap.Y and ptr.Y <= ap.Y + fs.Y then
				if w.frame.ZIndex >= bestZ then
					bestZ = w.frame.ZIndex
					bestId = id
				end
			end
		end
	end
	return bestId
end

local function syncBrowserWindowAppearance()
	local bw = openWindows["Browser"]
	if not bw then
		return
	end
	local tabId = activeBrowserTab
	local theme = APP_THEMES[tabId] or APP_THEMES.Orders
	local appCfg = APPS_BY_ID[tabId] or WEB_SITES[tabId] or APPS_BY_ID.Browser
	bw.frame.BackgroundColor3 = theme.winBg
	if bw.stroke then
		bw.stroke.Color = theme.border
	end
	bw.titleBar.BackgroundColor3 = theme.titleBg
	bw.titleIco.Image = APP_ICONS[tabId] or APP_ICONS.Orders
	bw.titleLbl.Text = "Браузер: " .. (appCfg.fullTitle or appCfg.label or tabId)
	bw.titleLbl.TextColor3 = theme.titleText
	bw.body.BackgroundColor3 = theme.winBg
end

refreshTaskbar = function()
	if not taskbarAppsFrame then return end
	UIKit.ClearContent(taskbarAppsFrame)
	local order = 0
	for winKey, win in pairs(openWindows) do
		order += 1
		local app = APPS_BY_ID[winKey] or APPS_BY_ID.Browser
		local labelText = app.title or winKey
		local iconImg = APP_ICONS[winKey] or ""
		if winKey == "Browser" then
			local site = WEB_SITES[activeBrowserTab]
			labelText = "Браузер · " .. (if site then site.label else activeBrowserTab)
			iconImg = APP_ICONS[activeBrowserTab] or APP_ICONS.Orders
		end
		local pill = makeBtn({
			Name = "TB_" .. winKey,
			Text = "",
			Size = UDim2.fromOffset(if winKey == "Browser" then 164 else 118, 30),
			Bg = if not win.minimized then UIKit.Theme.Chrome else Color3.fromRGB(54, 57, 63),
			StrokeCol = if not win.minimized then UIKit.Theme.BorderPaper else UIKit.Theme.BorderBright,
			LayoutOrder = order,
			OnClick = function()
				if win.minimized then
					win.minimized = false
					win.frame.Visible = true
				end
				topZIndex += 1
				for otherId, ow in pairs(openWindows) do
					if otherId ~= winKey and ow.frame.ZIndex >= topZIndex then
						ow.frame.ZIndex = math.max(10, topZIndex - 1)
					end
				end
				win.frame.ZIndex = topZIndex
				forceRenderNext = true
				refreshTaskbar()
				ComputerOS.Render(getState and getState() or nil)
			end,
			Parent = taskbarAppsFrame,
		})
		local ico = Instance.new("ImageLabel")
		ico.Size = UDim2.fromOffset(18, 18)
		ico.Position = UDim2.new(0, 7, 0.5, 0)
		ico.AnchorPoint = Vector2.new(0, 0.5)
		ico.BackgroundTransparency = 1
		ico.Image = iconImg
		ico.Parent = pill

		makeLbl({
			Text = labelText,
			Size = UDim2.new(1, -30, 1, 0),
			Position = UDim2.fromOffset(29, 0),
			Color = if not win.minimized then UIKit.Theme.Ink else UIKit.Theme.Text,
			Font = UIKit.FontBold,
			TextSize = 12,
			Wrap = false,
			Truncate = true,
			Parent = pill,
		})
	end
end

openBrowserTab = function(tabId: string, pushHist: boolean?)
	if not WEB_APP_IDS[tabId] then
		tabId = "Orders"
	end
	if not table.find(browserTabs, tabId) then
		table.insert(browserTabs, tabId)
	end
	if pushHist ~= false then
		if browserHistory[browserHistoryIdx] ~= tabId then
			while #browserHistory > browserHistoryIdx do
				table.remove(browserHistory)
			end
			table.insert(browserHistory, tabId)
			browserHistoryIdx = #browserHistory
		end
	end
	activeBrowserTab = tabId
	forceRenderNext = true
	syncBrowserWindowAppearance()
	if openWindows["Browser"] then
		refreshTaskbar()
		ComputerOS.Render(getState and getState() or nil)
	end
end

closeBrowserTab = function(tabId: string)
	local idx = table.find(browserTabs, tabId)
	if not idx then
		return
	end
	table.remove(browserTabs, idx)
	if #browserTabs == 0 then
		table.clear(browserHistory)
		browserHistoryIdx = 0
		activeBrowserTab = "Orders"
		local bw = openWindows["Browser"]
		if bw then
			bw.frame:Destroy()
			openWindows["Browser"] = nil
		end
		if activeDragWinId == "Browser" then
			activeDragWinId = nil
		end
		refreshTaskbar()
		return
	end
	if activeBrowserTab == tabId then
		local nextTab = browserTabs[math.min(idx, #browserTabs)]
		activeBrowserTab = nextTab
	end
	forceRenderNext = true
	syncBrowserWindowAppearance()
	refreshTaskbar()
	ComputerOS.Render(getState and getState() or nil)
end

navigateBrowserHistory = function(delta: number)
	local newIdx = browserHistoryIdx + delta
	if newIdx < 1 or newIdx > #browserHistory then
		return
	end
	browserHistoryIdx = newIdx
	openBrowserTab(browserHistory[newIdx], false)
end

function ComputerOS.FocusOrOpenApp(appId: string)
	if not windowsLayer then
		return
	end
	startMenuOpen = false
	if startMenuPopup then startMenuPopup.Visible = false end
	forceRenderNext = true

	local winKey = appId
	if WEB_APP_IDS[appId] then
		openBrowserTab(appId, true)
		winKey = "Browser"
	elseif appId == "Browser" then
		if #browserTabs == 0 then
			openBrowserTab("NewTab", true)
		end
	elseif not APPS_BY_ID[appId] then
		return
	end

	local existing = openWindows[winKey]
	if existing then
		existing.minimized = false
		existing.frame.Visible = true
		topZIndex += 1
		for otherId, ow in pairs(openWindows) do
			if otherId ~= winKey and ow.frame.ZIndex >= topZIndex then
				ow.frame.ZIndex = math.max(10, topZIndex - 1)
			end
		end
		existing.frame.ZIndex = topZIndex
		if winKey == "Browser" then
			syncBrowserWindowAppearance()
		end
		refreshTaskbar()
		ComputerOS.Render(getState and getState() or nil)
		return
	end

	local themeKey = if winKey == "Browser" then activeBrowserTab else winKey
	local app = APPS_BY_ID[themeKey] or APPS_BY_ID.Browser
	local theme = APP_THEMES[themeKey] or APP_THEMES.Orders
	topZIndex += 1
	
	

	local winFrame = UIKit.MakeFrame({
		Name = "Win_" .. winKey,
		Size=UDim2.new(1,-124,1,-28),
		Position=UDim2.fromOffset(108,14),
		BackgroundColor3 = theme.winBg,
		Stroke = true,
		StrokeColor = theme.border,
		StrokeThickness = 2,
		Corner = false,
		ClipsDescendants = true,
		ZIndex = topZIndex,
		Parent = windowsLayer,
	})
	winFrame.Active = true
	local winStroke = winFrame:FindFirstChildOfClass("UIStroke")
	for _, ow in pairs(openWindows) do
		if ow.frame.ZIndex >= topZIndex then
			ow.frame.ZIndex = math.max(10, topZIndex - 1)
		end
	end
	local uc = Instance.new("UISizeConstraint")
	uc.MinSize = Vector2.new(0,0)
	uc.Parent = winFrame

	local titleBar = makeBox({
		Name = "TitleBar",
		Size = UDim2.new(1, 0, 0, 36),
		Bg = theme.titleBg,
		StrokeCol = if theme.isLight then Color3.fromRGB(226, 232, 240) else Color3.fromRGB(30, 41, 59),
		Pad = { 10, 0 },
		Parent = winFrame,
	})
	titleBar.Active = true

	local titleIco = Instance.new("ImageLabel")
	titleIco.Size = UDim2.fromOffset(20, 20)
	titleIco.Position = UDim2.new(0, 0, 0.5, 0)
	titleIco.AnchorPoint = Vector2.new(0, 0.5)
	titleIco.BackgroundTransparency = 1
	titleIco.Image = APP_ICONS[themeKey] or APP_ICONS.Orders
	titleIco.Parent = titleBar

	local titleLbl = makeLbl({
		Text = if winKey == "Browser" then ("Браузер: " .. (app.fullTitle or app.title)) else (app.fullTitle or app.title),
		Size = UDim2.new(1, -104, 1, 0),
		Position = UDim2.fromOffset(28, 0),
		Color = theme.titleText,
		Font = UIKit.FontBold,
		TextSize = 14,
		Wrap = false,
		Truncate = true,
		Parent = titleBar,
	})

	-- Single topmost window focus & drag (no per-window UIS listeners!)
	winFrame.InputBegan:Connect(function(inp)
		if inp.UserInputType == Enum.UserInputType.MouseButton1 then
			local topId = getTopWindowAtPointer(getPointerDesktopCoords())
			if topId == winKey then
				topZIndex += 1
				for otherId, ow in pairs(openWindows) do
					if otherId ~= winKey and ow.frame.ZIndex >= topZIndex then
						ow.frame.ZIndex = math.max(10, topZIndex - 1)
					end
				end
				winFrame.ZIndex = topZIndex
				refreshTaskbar()
			end
		end
	end)
	titleBar.InputBegan:Connect(function(inp)
		if inp.UserInputType == Enum.UserInputType.MouseButton1 then
			local ptr = getPointerDesktopCoords()
			local topId = getTopWindowAtPointer(ptr)
			if topId ~= winKey then
				return
			end
			topZIndex += 1
			for otherId, ow in pairs(openWindows) do
				if otherId ~= winKey and ow.frame.ZIndex >= topZIndex then
					ow.frame.ZIndex = math.max(10, topZIndex - 1)
				end
			end
			winFrame.ZIndex = topZIndex
			activeDragWinId = winKey
			activeDragStartPtr = ptr
			activeDragStartPos = UDim2.fromOffset(winFrame.AbsolutePosition.X-windowsLayer.AbsolutePosition.X,winFrame.AbsolutePosition.Y-windowsLayer.AbsolutePosition.Y)
			refreshTaskbar()
		end
	end)

	makeBtn({
		Text = "_",
		Size = UDim2.fromOffset(26, 22),
		Position = UDim2.new(1, -30, 0.5, 0),
		AnchorPoint = Vector2.new(1, 0.5),
		Bg = UIKit.Theme.Chrome,
		Color = UIKit.Theme.Ink,
		StrokeCol = UIKit.Theme.BorderPaper,
		OnClick = function()
			local w = openWindows[winKey]
			if w then
				w.minimized = true
				w.frame.Visible = false
				if activeDragWinId == winKey then
					activeDragWinId = nil
				end
				refreshTaskbar()
			end
		end,
		Parent = titleBar,
	})
	makeBtn({
		Text = "×",
		Size = UDim2.fromOffset(26, 22),
		Position = UDim2.new(1, 0, 0.5, 0),
		AnchorPoint = Vector2.new(1, 0.5),
		Bg = UIKit.Theme.Primary,
		Color = UIKit.Theme.Text,
		StrokeCol = Color3.fromRGB(150, 51, 31),
		OnClick = function()
			winFrame:Destroy()
			openWindows[winKey] = nil
			if winKey == "Browser" then
				table.clear(browserTabs)
				table.clear(browserHistory)
				browserHistoryIdx = 0
				activeBrowserTab = "Orders"
			end
			if activeDragWinId == winKey then
				activeDragWinId = nil
			end
			refreshTaskbar()
		end,
		Parent = titleBar,
	})

	local bodyFrame = makeBox({
		Name = "WinBody",
		Size = UDim2.new(1, 0, 1, -36),
		Position = UDim2.fromOffset(0, 36),
		Bg = theme.winBg,
		Clips = true,
		Parent = winFrame,
	})

	openWindows[winKey] = {
		frame = winFrame,
		body = bodyFrame,
		titleBar = titleBar,
		titleLbl = titleLbl,
		titleIco = titleIco,
		stroke = winStroke,
		minimized = false,
	}
	refreshTaskbar()
	ComputerOS.Render(getState and getState() or nil)
end

local function captureScrollPositions(root: Instance): { [string]: Vector2 }
	local saved: { [string]: Vector2 } = {}
	for _, d in ipairs(root:GetDescendants()) do
		if d:IsA("ScrollingFrame") then
			saved[d.Name] = d.CanvasPosition
		end
	end
	return saved
end

local function restoreScrollPositions(root: Instance, saved: { [string]: Vector2 })
	for _, d in ipairs(root:GetDescendants()) do
		if d:IsA("ScrollingFrame") and saved[d.Name] then
			d.CanvasPosition = saved[d.Name]
		end
	end
end

function ComputerOS.Render(st: { [string]: any }?)
	-- UI callbacks may outlive the snapshot that created them while a field has focus.
	if getState then st = getState() or st end
	if not isOpen or not st then
		return
	end
	if st.serverTime then
		serverTimeOffset = st.serverTime - os.time()
	end
	if trayCashLbl then trayCashLbl.Text = UIKit.FormatMoney(st.cash) end
	if trayRepLbl then trayRepLbl.Text = string.format("%.2f ★", st.rating or 0) end
	if trayKwLbl then trayKwLbl.Text = string.format("%.1f кВт", st.powerLimitKw or 4.0) end
	if trayClockLbl then trayClockLbl.Text = os.date("%H:%M") end
	if watermarkLbl then
		watermarkLbl.Text = string.format("Foundry OS   ·   Слот %d", st.slotId or 1)
	end
	local repairTask=taskbarAppsFrame and taskbarAppsFrame.Parent:FindFirstChild("RepairTask")
	if repairTask then
		local socket,ready=repairReplacement(st)
		repairTask.Visible=socket~=nil
		taskbarAppsFrame.Visible=socket==nil
		repairTask.Text=if ready then "Замена в лотке · к верстаку" else "Ремонт · купить замену"
	end
	local deskGuide = desktopArea and desktopArea:FindFirstChild("WorkshopDeskGuide")
	if deskGuide then
		local order = st.activeOrder
		deskGuide.RepairLesson.Visible = not st.repairLessonDone and not order and st.firstOrder ~= "active"
		deskGuide.NextTask.Text = if order and FirstOrderGuide.IsReady(st,order.boardId) then "Устройство готово. Откройте заказ клиента и сдайте работу." elseif order then "Заказ уже принят. Откройте его, чтобы свериться с заданием." elseif st.firstOrder=="active" then "Начните с заказов. На бирже вас ждёт первая заявка Артёма." else "Следующую работу можно выбрать на бирже заказов." 
	end
	-- Update Icon Notification Badges
	local finishedN = #(st.finishedDevices or {})
	local mailAlert = (st.pendingComplaint ~= nil) or ((st.rentDue or 0) > 0)
	local bizSnap = st.business or {}
	local taxDue = (bizSnap.finance and bizSnap.finance.taxDue) or 0
	local unclaimedAch = (bizSnap.career and bizSnap.career.unclaimedCount) or 0
	for appId, badge in pairs(iconBadges) do
		if appId == "Market" and finishedN > 0 then
			badge.Visible = true
			badge.Text = tostring(finishedN)
			badge.BackgroundColor3 = UIKit.Theme.Green
		elseif appId == "Mail" and mailAlert then
			badge.Visible = true
			badge.Text = "!"
			badge.BackgroundColor3 = UIKit.Theme.Red
		elseif appId == "Business" and (taxDue > 0 or unclaimedAch > 0) then
			badge.Visible = true
			badge.Text = if taxDue > 0 then "!" else tostring(unclaimedAch)
			badge.BackgroundColor3 = if taxDue > 0 then UIKit.Theme.Red else UIKit.Theme.Primary
		elseif appId == "Orders" and st.activeOrder ~= nil then
			badge.Visible = true
			badge.Text = "1"
			badge.BackgroundColor3 = UIKit.Theme.Accent
		else
			badge.Visible = false
		end
	end

	-- Live 1Hz timer tick without rebuilding windows when state hasn't mutated
	tickLiveTimers()
	local sig = computeStateSig(st)
	if not forceRenderNext then
		if sig == lastRenderSig then return end
		-- A live snapshot must not destroy the search, address, or command being typed.
		local focusedInput = UserInputService:GetFocusedTextBox()
		if focusedInput and windowsLayer and focusedInput:IsDescendantOf(windowsLayer) then return end
	end
	forceRenderNext = false
	lastRenderSig = sig
	table.clear(liveTimerLabels)

	for appId, win in pairs(openWindows) do
		if win.frame.Visible then
			local scrollSaved = captureScrollPositions(win.body)
			for _, ch in ipairs(win.body:GetChildren()) do
				ch:Destroy()
			end
			if appId == "Browser" then
				syncBrowserWindowAppearance()
				local appHelpers = {
					makeBox = makeBox,
					makeLbl = makeLbl,
					makeBtn = makeBtn,
					makeRow = makeRow,
					makeScrollPane = makeScrollPane,
					makeWebChrome = makeWebChrome,
					invoke = invoke,
					registerLiveTimer = registerLiveTimer,
					formatSeconds = formatSeconds,
					goWorkbench = onWorkbenchCallback,
					requestRender = function()
						forceRenderNext = true
						ComputerOS.Render(getState and getState() or st)
					end,
					getServerOffset = function()
						return serverTimeOffset
					end,
				}
				if activeBrowserTab == "Orders" then renderOrdersApp(win.body, st)
				elseif activeBrowserTab == "Messages" then MessagesApp.Render(win.body, st, appHelpers)
				elseif activeBrowserTab == "Shop" then renderShopApp(win.body, st)
				elseif activeBrowserTab == "Market" then renderMarketApp(win.body, st)
				elseif activeBrowserTab == "GlobalTech" then CompetitionApp.Render(win.body, st, appHelpers)
				elseif activeBrowserTab == "Business" then BusinessApp.Render(win.body, st, appHelpers)
				elseif activeBrowserTab == "News" then renderNewsApp(win.body, st)
				elseif activeBrowserTab=="Mail" then renderMailApp(win.body,st)
				else renderNewTabApp(win.body, st)
				end
			elseif appId == "Tools" then renderToolsApp(win.body, st)
			
			elseif appId == "Manual" then renderManualApp(win.body, st)
			end
			restoreScrollPositions(win.body, scrollSaved)
		end
	end
end

function ComputerOS.Init(playerGui: Instance, reqFn, getFn, applyFn, toastFn, onCloseFn, onMenuFn, onWorkbenchFn)
	sendRequest = reqFn
	getState = getFn
	applyState = applyFn
	pushToast = toastFn
	onClosedCallback = onCloseFn
	onReturnMenuCallback = onMenuFn
	onWorkbenchCallback = onWorkbenchFn

	local gui = Instance.new("ScreenGui")
	gui.Name = "ComputerOSGui"
	gui.IgnoreGuiInset = true
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 30
	gui.Enabled = false
	gui.Parent = playerGui
	osFullGui = gui

	local sGui = Instance.new("SurfaceGui")
	sGui.Name = "ComputerOS3DSurface"
	sGui.Face = Enum.NormalId.Front
	sGui.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
	sGui.CanvasSize = Vector2.new(CANVAS_W, CANVAS_H)
	sGui.LightInfluence = 0
	sGui.AlwaysOnTop = false
	sGui.MaxDistance = 40
	sGui.ClipsDescendants = true
	sGui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	sGui.ResetOnSpawn = false
	sGui.Active = false
	sGui.Enabled = false
	sGui.Adornee = resolvePCPlate()
	sGui.Parent = playerGui
	osSurfaceGui = sGui

	local sHud = Instance.new("ScreenGui")
	sHud.Name = "ComputerOSSeatedBar"
	sHud.IgnoreGuiInset = false
	sHud.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	sHud.ResetOnSpawn = false
	sHud.DisplayOrder = 25
	sHud.Enabled = false
	sHud.Parent = playerGui
	seatedHudGui = sHud

	local seatedPill = makeBox({
		Name = "SeatedControlPill",
		Size = UDim2.fromOffset(528, 44),
		Position = UDim2.new(0.5, 0, 0, 8),
		AnchorPoint = Vector2.new(0.5, 0),
		Bg = UIKit.Theme.Bg,
		Trans = 0,
		StrokeCol = UIKit.Theme.Border,
		StrokeThick = 2,
		Pad = 6,
		Parent = sHud,
	})
	local pillList = UIKit.MakeList(seatedPill, 8, Enum.FillDirection.Horizontal)
	pillList.VerticalAlignment = Enum.VerticalAlignment.Center
	pillList.HorizontalAlignment = Enum.HorizontalAlignment.Center
	zoomBadgeLbl = makeLbl({
		Name = "SeatedZoomBadge",
		Text = "Зум: 100% [Колесо]",
		Size = UDim2.fromOffset(152, 28),
		TextSize = 12,
		Font = UIKit.FontMono,
		Color = UIKit.Theme.Muted,
		AlignX = Enum.TextXAlignment.Center,
		LayoutOrder = 1,
		Parent = seatedPill,
	})
	makeBtn({
		Name = "BtnSeatedFullscreen",
		Text = "Во весь экран [F]",
		Size = UDim2.fromOffset(180, 30),
		Bg = UIKit.Theme.Accent,
		LayoutOrder = 2,
		OnClick = function() ComputerOS.SetFullscreen(true) end,
		Parent = seatedPill,
	})
	makeBtn({
		Name = "BtnSeatedStand",
		Text = "Встать [Tab]",
		Size = UDim2.fromOffset(148, 30),
		Bg = UIKit.Theme.Primary,
		LayoutOrder = 3,
		OnClick = function() ComputerOS.Close() end,
		Parent = seatedPill,
	})

	-- Physical monitor bezel frame around fullscreen OS viewport
	local bezel = UIKit.MakeFrame({
		Name = "MonitorBezel",
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Color3.fromRGB(22, 23, 25),
		Corner = false,
		Parent = gui,
	})
	monitorBezel = bezel
	local pad = Instance.new("UIPadding")
	pad.PaddingTop = UDim.new(0, 56)
	pad.PaddingLeft = UDim.new(0, 14)
	pad.PaddingRight = UDim.new(0, 14)
	pad.PaddingBottom = UDim.new(0, 26)
	pad.Parent = bezel

	makeLbl({
		Name = "MonitorLogo",
		Text = "FOUNDRY WORKSTATION",
		Size = UDim2.fromOffset(220, 18),
		Position = UDim2.new(0.5, 0, 1, 22),
		AnchorPoint = Vector2.new(0.5, 1),
		TextSize = 11,
		Font = UIKit.FontBold,
		Color = Color3.fromRGB(90, 92, 98),
		AlignX = Enum.TextXAlignment.Center,
		Parent = bezel,
	})
	makeBox({
		Size = UDim2.fromOffset(6, 6),
		Position = UDim2.new(1, -8, 1, 16),
		AnchorPoint = Vector2.new(1, 1),
		Bg = UIKit.Theme.GreenDark,
		Parent = bezel,
	})

	local screen = UIKit.MakeFrame({
		Name = "MonitorScreen",
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Color3.fromRGB(59, 77, 94),
		Stroke = true,
		StrokeColor = Color3.fromRGB(42, 44, 48),
		StrokeThickness = 2,
		Corner = false,
		ClipsDescendants = true,
		Parent = sGui,
	})
	monitorScreen = screen

	-- Desktop area above taskbar
	local dArea = UIKit.MakeFrame({
		Name = "DesktopArea",
		Size = UDim2.new(1, 0, 1, -44),
		BackgroundColor3 = Color3.fromRGB(59, 77, 94),
		Corner = false,
		ClipsDescendants = true,
		Parent = screen,
	})
	desktopArea = dArea

	local wallpaper=Instance.new("ImageLabel")
	wallpaper.Name="DesktopWallpaper";wallpaper.Visible=false;wallpaper.Size=UDim2.fromScale(1,1);wallpaper.Image="";wallpaper.BackgroundColor3=Color3.fromRGB(59,77,94);wallpaper.Parent=dArea
	local shortcuts=makeBox({Name="DesktopIcons",Size=UDim2.fromOffset(92,580),Position=UDim2.fromOffset(10,8),Trans=1,Parent=dArea})
	UIKit.MakeList(shortcuts,4)
	for i,id in {"Orders","Messages","Shop","Market","GlobalTech","Business","Mail","Tools","Manual"} do
		local app = APPS_BY_ID[id]
		local tile=makeBtn({Name="Icon_"..id,Text="",Bg=UIKit.Theme.Bg,Trans=1,Size=UDim2.fromOffset(86,54),LayoutOrder=i,OnClick=function() ComputerOS.FocusOrOpenApp(id) end,Parent=shortcuts})
		local icoBox = makeBox({
			Size = UDim2.fromOffset(34, 34),
			Position = UDim2.new(0.5, 0, 0, 1),
			AnchorPoint = Vector2.new(0.5, 0),
			Bg = if id == "Tools" then UIKit.Theme.Bg elseif id == "Manual" then UIKit.Theme.Paper else app.color,
			StrokeCol = UIKit.Theme.Ink,
			StrokeThick = 2,
			Parent = tile,
		})
		if id == "Tools" or id == "Manual" then
			makeLbl({Text=if id=="Tools" then ">_" else "TXT",Size=UDim2.fromScale(1,1),Color=if id=="Tools" then UIKit.Theme.Green else UIKit.Theme.Ink,Font=Enum.Font.Code,TextSize=14,AlignX=Enum.TextXAlignment.Center,Parent=icoBox})
		else
			local icoImg = Instance.new("ImageLabel")
			icoImg.Size = UDim2.fromOffset(20, 20)
			icoImg.Position = UDim2.fromScale(0.5, 0.5)
			icoImg.AnchorPoint = Vector2.new(0.5, 0.5)
			icoImg.BackgroundTransparency = 1
			icoImg.Image = APP_ICONS[id] or ""
			icoImg.Parent = icoBox
		end
		makeLbl({Text=app.title,Position=UDim2.fromOffset(0,36),Size=UDim2.new(1,0,0,17),Color=UIKit.Theme.Text,Font=UIKit.FontBold,TextSize=11,AlignX=Enum.TextXAlignment.Center,Truncate=true,Parent=tile})
	end
	local deskGuide = makeBox({Name="WorkshopDeskGuide",Position=UDim2.fromOffset(116,20),Size=UDim2.new(0.65,0,0,244),Bg=Color3.fromRGB(242,244,235),Pad=14,Corner=6,Parent=dArea})
	UIKit.MakeList(deskGuide,5)
	makeLbl({Text="Рабочий компьютер",Size=UDim2.new(1,0,0,28),TextSize=21,Font=UIKit.FontBold,Color=UIKit.Theme.Ink,LayoutOrder=1,Parent=deskGuide})
	makeLbl({Name="NextTask",Text="",Size=UDim2.new(1,0,0,42),TextSize=15,Color=UIKit.Theme.Ink,LayoutOrder=2,Parent=deskGuide})
	makeBtn({Name="OpenContracts",Text="Открыть заказы",Size=UDim2.new(1,0,0,36),LayoutOrder=3,Bg=Color3.fromRGB(29,99,75),OnClick=function() ComputerOS.FocusOrOpenApp("Orders") end,Parent=deskGuide})
	makeLbl({Text="В магазине покупают детали. В переписке обсуждают заявки с клиентами.",Size=UDim2.new(1,0,0,44),TextSize=13,Color=Color3.fromRGB(62,85,74),LayoutOrder=4,Parent=deskGuide})
	makeBtn({Name="RepairLesson",Text="Обучение ремонту · выбрать заявку",Size=UDim2.new(1,0,0,36),LayoutOrder=5,Bg=Color3.fromRGB(53,74,88),OnClick=function()
		siteView.channel="Ремонт"
		selectedOrderId=nil
		forceRenderNext=true
		ComputerOS.FocusOrOpenApp("Orders")
		ComputerOS.Render(getState and getState() or nil)
	end,Parent=deskGuide})
	watermarkLbl=makeLbl({Text="",Visible=false,Position=UDim2.new(1,-14,1,-10),Size=UDim2.fromOffset(255,24),AnchorPoint=Vector2.new(1,1),Color=Color3.fromRGB(197,217,225),TextSize=12,AlignX=Enum.TextXAlignment.Right,Parent=dArea})
	local wLayer = UIKit.MakeFrame({
		Name = "WindowsLayer",
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		Corner = false,
		ZIndex = 10,
		Parent = dArea,
	})
	windowsLayer = wLayer

	-- Start Menu Popup
	local sMenu = makeBox({
		Name = "StartMenu",
		Size = UDim2.fromOffset(270, 396),
		Position = UDim2.new(0, 8, 1, -6),
		AnchorPoint = Vector2.new(0, 1),
		Bg = UIKit.Theme.Chrome,
		Trans = 0,
		StrokeCol = Color3.fromRGB(74, 72, 67),
		StrokeThick = 2,
		Pad = 10,
		ZIndex = 90,
		Parent = dArea,
	})
	sMenu.Visible = false
	UIKit.MakeList(sMenu, 5)
	makeLbl({ Text = "Foundry OS", Size = UDim2.new(1, 0, 0, 26), Bg = UIKit.Theme.Accent, TextSize = 14, Font = UIKit.FontBold, Color = UIKit.Theme.Text, PadX = 8, LayoutOrder = 1, Parent = sMenu })

	for i,id in {"Browser","Manual","Tools"} do
		local app=APPS_BY_ID[id]
		local mBtn = makeBtn({
			Text = "",
			Size = UDim2.new(1, 0, 0, 30),
			Bg = UIKit.Theme.Paper,
			StrokeCol = UIKit.Theme.BorderPaper,
			LayoutOrder = 1 + i,
			OnClick = function() ComputerOS.FocusOrOpenApp(app.id) end,
			Parent = sMenu,
		})
		local mIco = Instance.new("ImageLabel")
		mIco.Size = UDim2.fromOffset(20, 20)
		mIco.Position = UDim2.new(0, 8, 0.5, 0)
		mIco.AnchorPoint = Vector2.new(0, 0.5)
		mIco.BackgroundTransparency = 1
		mIco.Image = APP_ICONS[app.id] or ""
		mIco.Parent = mBtn
		makeLbl({ Text = app.urlTitle or app.title, Size = UDim2.new(1, -38, 1, 0), Position = UDim2.fromOffset(34, 0), Color = UIKit.Theme.Ink, Font = UIKit.FontBold, TextSize = 13, Parent = mBtn })
	end

	makeBtn({
		Text = "Перезагрузить ПК",
		Size = UDim2.new(1, 0, 0, 28),
		TextSize = 12,
		Bg = UIKit.Theme.PaperAlt,
		Color = UIKit.Theme.Ink,
		StrokeCol = UIKit.Theme.BorderPaper,
		LayoutOrder = 20,
		OnClick = function()
			startMenuOpen = false
			sMenu.Visible = false
			isPoweredOn = false
			ComputerOS.Close()
		end,
		Parent = sMenu,
	})
	makeBtn({
		Text = "Выйти в Главное меню",
		Size = UDim2.new(1, 0, 0, 28),
		TextSize = 12,
		Bg = UIKit.Theme.PaperAlt,
		Color = UIKit.Theme.Ink,
		StrokeCol = UIKit.Theme.BorderPaper,
		LayoutOrder = 21,
		OnClick = function()
			startMenuOpen = false
			sMenu.Visible = false
			ComputerOS.Close()
			if onReturnMenuCallback then onReturnMenuCallback("ReturnToMenu") end
		end,
		Parent = sMenu,
	})
	makeBtn({
		Text = "Встать из-за ПК [Tab]",
		Size = UDim2.new(1, 0, 0, 30),
		TextSize = 12,
		Bg = UIKit.Theme.Primary,
		Color = UIKit.Theme.Text,
		LayoutOrder = 22,
		OnClick = function()
			startMenuOpen = false
			sMenu.Visible = false
			ComputerOS.Close()
		end,
		Parent = sMenu,
	})
	startMenuPopup = sMenu

	-- Classic OS Taskbar
	local taskbar = makeBox({
		Name = "Taskbar",
		Size = UDim2.new(1, 0, 0, 44),
		Position = UDim2.new(0, 0, 1, 0),
		AnchorPoint = Vector2.new(0, 1),
		Bg = Color3.fromRGB(35, 37, 41),
		Trans = 0,
		StrokeCol = Color3.fromRGB(74, 77, 84),
		StrokeThick = 2,
		Pad = 6,
		ZIndex = 95,
		Parent = screen,
	})
	makeBtn({
		Name = "StartBtn",
		Text = "Пуск",
		Size = UDim2.fromOffset(76, 32),
		Bg = UIKit.Theme.GreenDark,
		Color = UIKit.Theme.Text,
		OnClick = function()
			startMenuOpen = not startMenuOpen
			sMenu.Visible = startMenuOpen
		end,
		Parent = taskbar,
	})

	local tbApps = makeBox({
		Name = "OpenWindowsBar",
		Size = UDim2.new(1, -586, 1, 0),
		Position = UDim2.fromOffset(86, 0),
		Trans = 1,
		Parent = taskbar,
	})
	UIKit.MakeList(tbApps, 6, Enum.FillDirection.Horizontal).VerticalAlignment = Enum.VerticalAlignment.Center
	taskbarAppsFrame = tbApps
	local repairTask=makeBtn({Name="RepairTask",Text="Ремонт · открыть магазин",Position=UDim2.fromOffset(86,0),Size=UDim2.fromOffset(185,32),Bg=UIKit.Theme.GreenDark,OnClick=function()
		local live=getState and getState()
		if not live then return end
		local socket,ready=repairReplacement(live)
		if socket and ready and onWorkbenchCallback then onWorkbenchCallback() elseif socket then ComputerOS.FocusOrOpenApp("Shop") end
	end,Parent=taskbar})
	repairTask.Visible=false

	local trayFrame = makeBox({
		Name = "SystemTray",
		Size = UDim2.fromOffset(486, 32),
		Position = UDim2.new(1, 0, 0.5, 0),
		AnchorPoint = Vector2.new(1, 0.5),
		Trans = 1,
		Parent = taskbar,
	})
	local trL = UIKit.MakeList(trayFrame, 6, Enum.FillDirection.Horizontal)
	trL.VerticalAlignment = Enum.VerticalAlignment.Center
	trL.HorizontalAlignment = Enum.HorizontalAlignment.Right

	trayCashLbl = makeLbl({ Text = "$0", Size = UDim2.fromOffset(58, 24), Bg = UIKit.Theme.Bg, Color = UIKit.Theme.Green, Font = UIKit.FontMono, TextSize = 12, AlignX = Enum.TextXAlignment.Center, LayoutOrder = 1, Parent = trayFrame })
	trayRepLbl = makeLbl({ Text = "3.8 ★", Size = UDim2.fromOffset(52, 24), Bg = UIKit.Theme.Bg, Color = UIKit.Theme.Amber, Font = UIKit.FontMono, TextSize = 12, AlignX = Enum.TextXAlignment.Center, LayoutOrder = 2, Parent = trayFrame })
	trayKwLbl = makeLbl({ Text = "4.0 кВт", Size = UDim2.fromOffset(64, 24), Bg = UIKit.Theme.Bg, Color = UIKit.Theme.Cyan, Font = UIKit.FontMono, TextSize = 12, AlignX = Enum.TextXAlignment.Center, LayoutOrder = 3, Parent = trayFrame })
	trayClockLbl = makeLbl({ Text = "00:00", Size = UDim2.fromOffset(44, 24), Color = UIKit.Theme.Muted, Font = UIKit.FontMono, TextSize = 12, AlignX = Enum.TextXAlignment.Center, LayoutOrder = 4, Parent = trayFrame })
	fullscreenBtn = makeBtn({
		Name = "FullscreenBtn",
		Text = "Во весь экран [F]",
		Size = UDim2.fromOffset(132, 28),
		TextSize = 12,
		Bg = UIKit.Theme.Card,
		StrokeCol = UIKit.Theme.BorderBright,
		LayoutOrder = 5,
		OnClick = function() ComputerOS.SetFullscreen(not isFullscreen) end,
		Parent = trayFrame,
	})
	makeBtn({
		Name = "ExitPCBtn",
		Text = "Встать [Tab]",
		Size = UDim2.fromOffset(96, 28),
		TextSize = 12,
		Bg = UIKit.Theme.Primary,
		LayoutOrder = 6,
		OnClick = function() ComputerOS.Close() end,
		Parent = trayFrame,
	})

	-- BIOS + Boot Splash Overlay inside MonitorScreen
	local boot = UIKit.MakeFrame({
		Name = "BootOverlay",
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Color3.fromRGB(6, 9, 14),
		Corner = false,
		Visible = false,
		ZIndex = 120,
		Padding = 40,
		Parent = screen,
	})
	bootLogLabel = UIKit.MakeLabel({
		Text = "TECH FOUNDRY BIOS v3.0",
		Size = UDim2.new(1, 0, 0, 160),
		Position = UDim2.fromOffset(0, 40),
		TextColor3 = Color3.fromRGB(74, 222, 128),
		Font = UIKit.FontMono,
		TextSize = 16,
		TextYAlignment = Enum.TextYAlignment.Top,
		Parent = boot,
	})
	local barTrack = UIKit.MakeFrame({
		Size = UDim2.fromOffset(380, 12),
		Position = UDim2.new(0.5, 0, 0.72, 0),
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundColor3 = Color3.fromRGB(24, 32, 46),
		Corner = 6,
		ClipsDescendants = true,
		Parent = boot,
	})
	bootBarFill = UIKit.MakeFrame({
		Size = UDim2.fromScale(0.05, 1),
		BackgroundColor3 = UIKit.Theme.Accent,
		Corner = 6,
		Parent = barTrack,
	})
	bootOverlay = boot

	-- Global single-window drag handler (only moves topmost hit-tested activeDragWinId)
	UserInputService.InputChanged:Connect(function(inp)
		if activeDragWinId and inp.UserInputType == Enum.UserInputType.MouseMovement and windowsLayer then
			local w = openWindows[activeDragWinId]
			if w and w.frame and w.frame.Parent and w.frame.Visible then
				local delta = getPointerDesktopCoords() - activeDragStartPtr
				local minX=0
				local maxX=math.max(minX,windowsLayer.AbsoluteSize.X-w.frame.AbsoluteSize.X)
				local maxY=math.max(7,windowsLayer.AbsoluteSize.Y-w.frame.AbsoluteSize.Y)
				w.frame.Position = UDim2.fromOffset(
					math.clamp(activeDragStartPos.X.Offset + delta.X, minX, maxX),
					math.clamp(activeDragStartPos.Y.Offset + delta.Y, 6, maxY)
				)
			else
				activeDragWinId = nil
			end
		end
	end)
	UserInputService.InputEnded:Connect(function(inp)
		if inp.UserInputType == Enum.UserInputType.MouseButton1 then
			activeDragWinId = nil
		end
	end)
end

local function updateZoomBadge()
	if zoomBadgeLbl then
		zoomBadgeLbl.Text = string.format("Зум: %d%% [Колесо]", math.round(100 + pcZoomTarget * 55))
		zoomBadgeLbl.TextColor3 = if pcZoomTarget > 0.05 then UIKit.Theme.Cyan else UIKit.Theme.Muted
	end
end

local function isPointerOverScrollableWindow(deltaZ: number): boolean
	if UserInputService:IsMouseButtonPressed(Enum.UserInputType.MouseButton2) then
		return false
	end
	if not windowsLayer then
		return false
	end
	local ptr = getPointerDesktopCoords()
	local bestZ = -1
	local bestFrame: Frame? = nil
	for _, w in pairs(openWindows) do
		if w.frame and w.frame.Visible and not w.minimized and w.body and w.frame.ZIndex >= bestZ then
			local ap = w.frame.AbsolutePosition
			local fs = w.frame.AbsoluteSize
			if ptr.X >= ap.X and ptr.X <= ap.X + fs.X and ptr.Y >= ap.Y and ptr.Y <= ap.Y + fs.Y then
				bestZ = w.frame.ZIndex
				bestFrame = w.body
			end
		end
	end
	if bestFrame then
		for _, desc in ipairs(bestFrame:GetDescendants()) do
			if desc:IsA("ScrollingFrame") and desc.Visible then
				local bp = desc.AbsolutePosition
				local bs = desc.AbsoluteSize
				if ptr.X >= bp.X and ptr.X <= bp.X + bs.X and ptr.Y >= bp.Y and ptr.Y <= bp.Y + bs.Y then
					local maxY = math.max(0, desc.AbsoluteCanvasSize.Y - bs.Y)
					if maxY > 4 then
						local cy = desc.CanvasPosition.Y
						if deltaZ < 0 and cy < maxY - 2 then
							return true
						elseif deltaZ > 0 and cy > 2 then
							return true
						end
					end
				end
			end
		end
	end
	return false
end

function ComputerOS.SetFullscreen(enabled: boolean)
	local flag = (enabled == true)
	savedFullscreenPref = flag
	if not isOpen then
		isFullscreen = false
		applyDisplayMode()
		return
	end
	isFullscreen = flag
	applyDisplayMode()
end

function ComputerOS.IsFullscreen(): boolean
	return isFullscreen
end

function ComputerOS.SetPCZoom(alpha: number)
	pcZoomTarget = math.clamp(tonumber(alpha) or 0, 0, 1)
	updateZoomBadge()
end

function ComputerOS.GetPCZoom(): number
	return pcZoomTarget
end

function ComputerOS.Open(defaultAppId: string?)
	local current=getState and getState()
	if not defaultAppId and current and repairReplacement(current) then defaultAppId="Shop" end
	if not osFullGui or not osSurfaceGui or isOpen then
		if defaultAppId then ComputerOS.FocusOrOpenApp(defaultAppId) end
		return
	end
	isOpen = true
	if not defaultAppId then for _,win in openWindows do win.minimized=true;win.frame.Visible=false end;refreshTaskbar() end
	isFullscreen = savedFullscreenPref or (UserInputService.TouchEnabled and not UserInputService.MouseEnabled)
	pcZoomAlpha = pcZoomTarget
	forceRenderNext = true
	updateZoomBadge()
	startMenuOpen = false
	if startMenuPopup then startMenuPopup.Visible = false end

	local plr = Players.LocalPlayer
	local char = plr and plr.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if hum then
		savedWalkSpeed = hum.WalkSpeed
		savedJumpPower = hum.JumpPower
		hum.WalkSpeed = 0
		hum.JumpPower = 0
	end
	local ws = require(script.Parent.WorkshopContext).Get()
	local orderPC = ws and ws:FindFirstChild("OrderPC")
	local pcCam = orderPC and orderPC:FindFirstChild("PCCamPos")
	local pcFocus = orderPC and orderPC:FindFirstChild("PCCamFocus")
	local cam = Workspace.CurrentCamera
	local baseCamPos = if pcCam and pcCam:IsA("BasePart") then pcCam.Position else Vector3.new(-9.15, 4.92, -2.58)
	local baseCamFocus = if pcFocus and pcFocus:IsA("BasePart") then pcFocus.Position else Vector3.new(-12.144, 4.76, -2.646)
	local viewDir = (baseCamFocus - baseCamPos).Unit
	local centeredFocus = Vector3.new(baseCamFocus.X, baseCamFocus.Y + 0.055, baseCamFocus.Z)

	if cam then
		savedFov = cam.FieldOfView
		cam.CameraType = Enum.CameraType.Scriptable
		camFlyUntil = os.clock() + 0.43
		local initPos = baseCamPos + viewDir * (0.66 * pcZoomAlpha)
		local initFocus = baseCamFocus:Lerp(centeredFocus, pcZoomAlpha)
		StationMotion.Enter("PC",CFrame.lookAt(initPos, initFocus),50-8*pcZoomAlpha)
		task.spawn(function()
			while isOpen and StationMotion.Entering() do RunService.RenderStepped:Wait() end
			if isOpen then setCharacterHidden(true);applyDisplayMode() end
		end)
	end

	if pcWheelConn then
		pcWheelConn:Disconnect()
		pcWheelConn = nil
	end
	pcWheelConn = UserInputService.InputChanged:Connect(function(inp)
		if not isOpen or isFullscreen then
			return
		end
		if inp.UserInputType == Enum.UserInputType.MouseWheel then
			local dz = inp.Position.Z
			if math.abs(dz) > 0 and not isPointerOverScrollableWindow(dz) then
				local sens = tonumber(GameSettings.Get("zoomSensitivity")) or 1.0
				local step = (if dz > 0 then 0.25 else -0.25) * sens
				ComputerOS.SetPCZoom(pcZoomTarget + step)
			end
		end
	end)

	if pcRenderConn then
		pcRenderConn:Disconnect()
		pcRenderConn = nil
	end
	pcRenderConn = RunService.RenderStepped:Connect(function(dt)
		if not isOpen or isFullscreen then
			return
		end
		local c = Workspace.CurrentCamera
		if not c or os.clock() < camFlyUntil or StationMotion.Entering() then
			return
		end
		pcZoomAlpha = pcZoomAlpha + (pcZoomTarget - pcZoomAlpha) * math.clamp(dt * 11, 0, 1)
		local vp = c.ViewportSize
		local m = UserInputService:GetMouseLocation()
		local nx = ((m.X / math.max(1, vp.X)) - 0.5) * 2
		local ny = ((m.Y / math.max(1, vp.Y)) - 0.5) * 2
		local pScale = 1 - 0.85 * pcZoomAlpha
		-- Monitors face +X (-X forward); screen horizontal axis runs along -Z
		local eyeOffset = Vector3.new(0, -ny * 0.04 * pScale, -nx * 0.09 * pScale)
		local focusOffset = Vector3.new(0, -ny * 0.18 * pScale, -nx * 0.28 * pScale)
		local zoomPos = baseCamPos + viewDir * (0.66 * pcZoomAlpha)
		local zoomFocus = baseCamFocus:Lerp(centeredFocus, pcZoomAlpha)
		local desired = CFrame.lookAt(zoomPos + eyeOffset, zoomFocus + focusOffset)
		c.CFrame = c.CFrame:Lerp(desired, math.clamp(dt * 8, 0, 1))
		c.FieldOfView = 50 - 8 * pcZoomAlpha
	end)

	applyDisplayMode()
	ComputerOS.Render(getState and getState() or nil)

	if not isPoweredOn and not isBooting and bootOverlay and bootLogLabel and bootBarFill then
		isBooting = true
		bootRun += 1
		local currentBoot = bootRun
		GarageAudio.SetComputerPowered(true)
		bootOverlay.Visible = true
		bootBarFill.Size = UDim2.fromScale(0.05, 1)
		bootLogLabel.Text = "TECH FOUNDRY BIOS v3.0 (C) Hardware Systems\nChecking CPU: FoundryCore X8 ... OK\nChecking Memory: 16384 MB DDR5 ... OK"
		SoundFX.Click(0.9)
		task.spawn(function()
			task.wait(0.35)
			if currentBoot ~= bootRun then return end
			bootLogLabel.Text = bootLogLabel.Text .. "\nDetecting NVMe0: TECH_FOUNDRY_OS_v3 ... BOOTING\nLoading Workshop Drivers & Multi-Theme Shell..."
			TweenService:Create(bootBarFill, TweenInfo.new(0.75, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
				Size = UDim2.fromScale(1, 1),
			}):Play()
			task.wait(0.80)
			if currentBoot ~= bootRun then return end
			if bootOverlay then bootOverlay.Visible = false end
			isBooting = false
			isPoweredOn = true
			if isOpen then
				SoundFX.Beep(true)
				if defaultAppId then
					ComputerOS.FocusOrOpenApp(defaultAppId)
				
				end
			end
		end)
	else
		if bootOverlay then bootOverlay.Visible = false end
		if defaultAppId then
			ComputerOS.FocusOrOpenApp(defaultAppId)
		end
	end
end

function ComputerOS.Close()
	if not isOpen then
		return
	end
	isOpen = false
	isBooting = false
	bootRun += 1
	if not isPoweredOn then GarageAudio.SetComputerPowered(false) end
	isFullscreen = false
	startMenuOpen = false
	activeDragWinId = nil
	if startMenuPopup then startMenuPopup.Visible = false end

	if pcWheelConn then
		pcWheelConn:Disconnect()
		pcWheelConn = nil
	end
	if pcRenderConn then
		pcRenderConn:Disconnect()
		pcRenderConn = nil
	end
	setCharacterHidden(false)
	StationMotion.Exit("PC")
	applyDisplayMode()

	local plr = Players.LocalPlayer
	local char = plr and plr.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if hum then
		hum.WalkSpeed = savedWalkSpeed
		hum.JumpPower = savedJumpPower
	end
	local cam = Workspace.CurrentCamera
	if cam then
		cam.CameraType = Enum.CameraType.Custom
		cam.FieldOfView = savedFov
	end
	if onClosedCallback then
		onClosedCallback()
	end
end

function ComputerOS.IsOpen(): boolean
	return isOpen
end

function ComputerOS.CloseBrowserTab(tabId: string)
	closeBrowserTab(tabId)
end

function ComputerOS.OpenNewBrowserTab()
	openBrowserTab("NewTab", true)
end

function ComputerOS.GetDebugState(): { [string]: any }
	local winIds = {}
	for k, _ in pairs(openWindows) do
		table.insert(winIds, k)
	end
	table.sort(winIds)
	return {
		isOpen = isOpen,
		isFullscreen = isFullscreen,
		savedFullscreenPref = savedFullscreenPref,
		isPoweredOn = isPoweredOn,
		pcZoom = pcZoomTarget,
		pcZoomAlpha = pcZoomAlpha,
		openWindowCount = #winIds,
		openWindowIds = winIds,
		browserTabs = table.clone(browserTabs),
		activeBrowserTab = activeBrowserTab,
		surfaceEnabled = osSurfaceGui and osSurfaceGui.Enabled,
		surfaceActive = osSurfaceGui and osSurfaceGui.Active,
		fullEnabled = osFullGui and osFullGui.Enabled,
		seatedBarEnabled = seatedHudGui and seatedHudGui.Enabled,
		canvasSize = osSurfaceGui and tostring(osSurfaceGui.CanvasSize),
	}
end

function ComputerOS.ResetPower()
	isPoweredOn = false
	isBooting = false
	bootRun += 1
	GarageAudio.SetComputerPowered(false)
	isFullscreen = false
	savedFullscreenPref = false
	pcZoomTarget = 0
	pcZoomAlpha = 0
	selectedOrderId = nil
	MessagesApp.SelectDialogue(nil)
	mailFilter = "All"
	siteView = {channel="Площадка", search="", stockOnly=false, sellerTab="Устройства", marketFilter="Все"}
	shopCategoryFilter = "All"
	confirmReset = false
	manualChapter = 0
	shopKitBoardId = "Powerbank20k"
	shopKitCount = 1
	activeDragWinId = nil
	table.clear(browserTabs)
	table.clear(browserHistory)
	browserHistoryIdx = 0
	activeBrowserTab = "Orders"
	lastRenderSig = ""
	forceRenderNext = true
	table.clear(liveTimerLabels)
	updateZoomBadge()
	for _, w in pairs(openWindows) do
		w.frame:Destroy()
	end
	table.clear(openWindows)
	refreshTaskbar()
	applyDisplayMode()
end

return ComputerOS
