local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Registry = Shared:WaitForChild("Registry")
local Assets = Shared:WaitForChild("Assets")
local ComponentModels = Assets:WaitForChild("Components")
local ToolModels = Assets:WaitForChild("Tools")

local Components = require(Registry:WaitForChild("Components"))
local Boards = require(Registry:WaitForChild("Boards"))
local Tools = require(Registry:WaitForChild("Tools"))

local UIKit = require(script.Parent:WaitForChild("UIKit"))
local SoundFX = require(script.Parent:WaitForChild("SoundFX"))
local GarageAudio = require(script.Parent:WaitForChild("GarageAudio"))
local ext = {
	Settings = require(script.Parent:WaitForChild("GameSettings")),
	Thermal = require(script.Parent:WaitForChild("ThermalCamera")),
	Flasher = require(script.Parent:WaitForChild("FirmwareFlasher")),
	HUD = require(script.Parent:WaitForChild("WorkbenchHUD")),
	presets = {},
	thermalBtn = nil,
	flashBtn = nil,
	contextStrip = nil,
	trayFilter = "All",
	usbDongle = nil,
	tempWrap = nil,
	tempDown = nil,
	tempLbl = nil,
	tempUp = nil,
}

local StationMotion = require(script.Parent.StationPresentation)
local DeskTools=require(script.Parent.DeskTools)
local mat=require(script.Parent.MatLayout)
local Workbench3D = {}

local PCB_TO_BOARD_ID = {
	PCB_Powerbank = "Powerbank20k",
	PCB_AudioAmp = "AudioAmpHiFi",
	PCB_MiniUPS = "MiniUPS12V",
	PCB_GaN100W = "GaN100W",
	PCB_DroneFC = "DroneFC",
}

local function isCaseItem(itemId: string?): boolean
	return itemId ~= nil and string.sub(itemId, 1, 5) == "Case_"
end

-- Model visual alignment so yawDeg=0 matches socket PolarityHint & PCB edge
local BASE_YAW_OFFSET = {
	Battery18650 = 180, -- + cap points +X (right) at yaw=0
	Capacitor = 180,    -- silver (-) stripe points -X (left) at yaw=0
	USBC = 180,         -- port mouth faces +X (board outer right edge)
	ControllerIC = 0,
	PCB_Powerbank = 0,
	PCB_AudioAmp = 0,
	PCB_MiniUPS = 0,
	PCB_GaN100W = 0,
	PCB_DroneFC = 0,
	ToroidCoil = 0,
	MosfetTO220 = 0,    -- heatsink flange -Z, IRF540N markings +Z
	AudioJack35 = 0,    -- gold barrel faces +X outward
	SMDFuse = 0,
	GaNFet = 0,
	TransformerHF = 0,
	GyroIMU = 0,
	Case_Powerbank = 0,
	Case_AudioAmp = 0,
	Case_MiniUPS = 0,
	Case_GaN100W = 0,
	Case_DroneFC = 0,
}

-- Vertical offset from socket surface (PCB silkscreen top) so part bottoms/leads seat properly
local SEAT_Y_OFFSET = {
	Battery18650 = 0.115,
	Capacitor = 0.162,
	ControllerIC = 0.055,
	USBC = 0.004,
	PCB_Powerbank = 0.055,
	PCB_AudioAmp = 0.055,
	PCB_MiniUPS = 0.055,
	PCB_GaN100W = 0.055,
	PCB_DroneFC = 0.055,
	ToroidCoil = -0.040,
	MosfetTO220 = -0.040,
	AudioJack35 = -0.022,
	SMDFuse = 0.002,
	GaNFet = 0.015,
	TransformerHF = 0.002,
	GyroIMU = 0.014,
	Case_Powerbank = 0.030,
	Case_AudioAmp = 0.030,
	Case_MiniUPS = 0.030,
	Case_GaN100W = 0.030,
	Case_DroneFC = 0.030,
	Rock = 0.138,
}

local TRAY_SCALE = {
	PCB_Powerbank = 0.105,
	PCB_AudioAmp = 0.105,
	PCB_MiniUPS = 0.105,
	PCB_GaN100W = 0.105,
	PCB_DroneFC = 0.105,
	Case_Powerbank = 0.100,
	Case_AudioAmp = 0.100,
	Case_MiniUPS = 0.100,
	Case_GaN100W = 0.100,
	Case_DroneFC = 0.100,
	Battery18650 = 0.30,
	ControllerIC = 0.44,
	Capacitor = 0.62,
	USBC = 0.62,
	ToroidCoil = 0.48,
	MosfetTO220 = 0.52,
	AudioJack35 = 0.52,
	SMDFuse = 0.78,
	GaNFet = 0.52,
	TransformerHF = 0.44,
	GyroIMU = 0.54,
	Rock = 0.50,
}

local MODE_NAMES = {
	Hands = "Руки [1]",
	Meter = "Мультиметр [2]",
	Flux = "Флюс [3]",
	Iron = "Паяльник [4]",
	Braid = "Оплётка [5]",
	Screwdriver = "Отвёртка [6]",
}

local METER_LABELS = {
	V = "V · напряжение",
	Ohm = "Ω · сопротивление",
	Beep = "♪ · прозвонка",
}

local MODE_BY_NUM = {
	[Enum.KeyCode.One] = "Hands",
	[Enum.KeyCode.Two] = "Meter",
	[Enum.KeyCode.Three] = "Flux",
	[Enum.KeyCode.Four] = "Iron",
	[Enum.KeyCode.Five] = "Braid",
	[Enum.KeyCode.Six] = "Screwdriver",
}

local Workshop: Instance? = nil
local Station: Instance? = nil
local BoardAnchor: BasePart? = nil
local TrayOrigin: BasePart? = nil
local DragPlane: BasePart? = nil
local CamPosPart: BasePart? = nil
local CamFocusPart: BasePart? = nil
local MeterScreenPlate: Instance? = nil

local function resolveStationRefs(): boolean
	if Workshop == require(script.Parent.WorkshopContext).Get() and BoardAnchor and BoardAnchor.Parent and DragPlane and CamPosPart and CamFocusPart and TrayOrigin then
		return true
	end
	Workshop = require(script.Parent.WorkshopContext).Get()
	Station = Workshop:WaitForChild("WorkbenchStation")
	BoardAnchor = Station:WaitForChild("BoardAnchor") :: BasePart
	TrayOrigin = Station:WaitForChild("TrayOrigin") :: BasePart
	DragPlane = Station:WaitForChild("DragPlane") :: BasePart
	CamPosPart = Station:WaitForChild("CamPos") :: BasePart
	CamFocusPart = Station:WaitForChild("CamFocus") :: BasePart
	MeterScreenPlate = Station:FindFirstChild("MeterScreenPlate")
	return BoardAnchor ~= nil
end

local isOpen = false
local busy = false
local toolMode = "Hands"
local RepairBenchGuide = require(script.Parent.RepairBenchGuide)
local journal: Frame?
local journalToggle: TextButton?
local journalRows: TextLabel?
local journalOpen: boolean? = nil
local autoMeter = false
local meterMode = "V"
local meterColor = Color3.fromRGB(176, 195, 208)
local normalColor = Color3.fromRGB(129, 216, 172)
local faultColor = Color3.fromRGB(255, 143, 133)
local modeColor = Color3.fromRGB(244, 197, 119)
local lastMeasurement: string? = nil
local meterReference: string? = nil
local heldPartUid: string? = nil
local heldItemId: string? = nil
local heldYaw = 0
local selectedPartUid: string? = nil
local lastTestResult: { [string]: any }? = nil

-- Active soldering state
local solderingPadId: string? = nil
local solderingPadPart: BasePart? = nil
local solderStartClock = 0
local solderTMin = 0.72
local solderTMax = 1.28
local solderBurnDelta = 0.55
local solderSetpointC = 350
local solderMaxScale = 2.2
local solderHeatGui: Frame? = nil
local solderHeatStroke: UIStroke? = nil
local solderHeatRule: Frame? = nil
local solderHeatTempLabel: TextLabel? = nil
local solderHeatPhaseLabel: TextLabel? = nil
local solderHeatTimeLabel: TextLabel? = nil
local solderHeatFill: Frame? = nil
local solderHeatNeedle: Frame? = nil
local solderLiveMelt: BasePart? = nil
local solderLiveHalo: BasePart? = nil
local stationLcdLabel: TextLabel? = nil
local lastBuiltToolId: string? = nil
local lastStationSyncKey: string? = nil
local stationAccentFolder: Folder? = nil

-- Live oscilloscope state
local scopeReady = false
local scopeHeaderLabel: TextLabel? = nil
local scopeDots: { Frame } = {}
local scopeTracePhase = 0
local scopeAccum = 0

-- Scene containers & cursors
local runtimeFolder: Folder? = nil
local trayFolder: Folder? = nil
local boardFolder: Model? = nil
local fxFolder: Folder? = nil
local cursorFolder: Folder? = nil

local cursorIronModel: Model? = nil
local cursorIronTip: BasePart? = nil
local cursorIronSmoke: ParticleEmitter? = nil
local cursorHeldModel: Model? = nil
local cursorProbesModel: Model? = nil
local cursorSyringeModel: Model? = nil
local cursorScrewdriverModel: Model? = nil
local cursorWick: Model? = nil

local hoverHighlight: Highlight? = nil
local padHoverRing: BasePart? = nil
local hoveredPadTag: BasePart? = nil
local hoveredPadTagCol: Color3? = nil
local padTagsLayer: Frame? = nil
type PadTagEntry = { hit: BasePart, label: TextLabel, stroke: UIStroke }
local padTagEntries: { PadTagEntry } = {}
local padTagByHit: { [BasePart]: PadTagEntry } = {}
local socketHighlightParts: { [string]: BasePart } = {}
local padClickParts: { BasePart } = {}
local trayClickParts: { BasePart } = {}
local installedSocketParts: { BasePart } = {}
local screwClickParts: { BasePart } = {}

local caseDropPart: BasePart? = nil
local pcbLedPart: BasePart? = nil
local pcbLedLight: PointLight? = nil

-- Camera restore & precision zoom state
local savedWalkSpeed = 16
local savedJumpPower = 50
local savedFov = 70
local targetCamCFrame = CFrame.new()
local camFlyUntil = 0
local zoomTarget = 0
local scope = { active=false, focus=nil, button=nil, scale=1, fov=12, targetFov=12, blend=0 }
local zoomAlpha = 0
local preferredSolderZoom = 0.65
local autoZoomTriggered = false
local hadActiveBoard = false
local currentAimTarget: Instance? = nil
local lastCursorWorld = Vector3.new(0, 3.55, -10.3)

-- UI references
local overlayRoot: Frame? = nil
local hintLabel: TextLabel? = nil
local tooltipFrame: Frame? = nil
local tooltipStroke: UIStroke? = nil
local tooltipAccentBar: Frame? = nil
local tooltipTitle: TextLabel? = nil
local tooltipSub: TextLabel? = nil
local partActionStrip: Frame? = nil
local boardTelemetryLabel: TextLabel? = nil
local dockButtons: { [string]: TextButton } = {}
local meterSubButtons: { [string]: TextButton } = {}
local startBoardBtn: TextButton? = nil
local installCaseBtn: TextButton? = nil
local testPowerBtn: TextButton? = nil
local packBoardBtn: TextButton? = nil
local deliverBtn: TextButton? = nil
local discardBtn: TextButton? = nil
local rotateBtn: TextButton? = nil

local renderConn: RBXScriptConnection? = nil
local inputBeganConn: RBXScriptConnection? = nil
local inputChangedConn: RBXScriptConnection? = nil
local inputEndedConn: RBXScriptConnection? = nil
local pointerTouch: InputObject? = nil
local pointerDown = false
local lastSceneSignature: string? = nil
local seatingSocket: string? = nil
local seatingScrewIndex: number? = nil
local seatingCover = false

local sendRequest: ((string, { [string]: any }?) -> { [string]: any })? = nil
local getState: (() -> { [string]: any }?)? = nil
local pushToast: ((string, Color3?) -> ())? = nil
local onClosedCallback: (() -> ())? = nil

local function getBoardAnchorCFrame(): CFrame
	resolveStationRefs()
	local state=getState and getState()
	return mat.anchor(state and state.activeBoard)
end

local function ensureRuntimeFolders()
	if not runtimeFolder or not runtimeFolder.Parent then
		local existing = Workspace:FindFirstChild("WB3D_Runtime")
		if existing then
			existing:Destroy()
		end
		local rf = Instance.new("Folder")
		rf.Name = "WB3D_Runtime"
		rf.Parent = Workspace
		runtimeFolder = rf

		trayFolder = Instance.new("Folder")
		trayFolder.Name = "Tray"
		trayFolder.Parent = rf

		boardFolder = Instance.new("Model")
		boardFolder.Name = "Board"
		boardFolder.Parent = rf

		fxFolder = Instance.new("Folder")
		fxFolder.Name = "FX"
		fxFolder.Parent = rf

		cursorFolder = Instance.new("Folder")
		cursorFolder.Name = "CursorTools"
		cursorFolder.Parent = rf

		stationAccentFolder = Instance.new("Folder")
		stationAccentFolder.Name = "StationAccent"
		stationAccentFolder.Parent = rf
	end
end

local function cloneCleanModel(template: Instance): Model?
	if not template or not template:IsA("Model") then
		return nil
	end
	local copy = template:Clone()
	for _, d in ipairs(copy:GetDescendants()) do
		if d:IsA("PackageLink") then
			d:Destroy()
		elseif d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide = false
			d.CanTouch = false
		end
	end
	return copy
end

function Workbench3D.UpdateLabPSU(voltsStr: string, ampsStr: string, statusStr: string, statusCol: Color3?)
	local ws = require(script.Parent.WorkshopContext).Get()
	local st = ws and ws:FindFirstChild("WorkbenchStation")
	local up = st and st:FindFirstChild("WorkbenchUpgrade")
	local psu = up and up:FindFirstChild("LabPSU")
	local plate = psu and psu:FindFirstChild("PSUScreenPlate")
	local gui = plate and plate:FindFirstChild("LabPSUGui")
	local frame = gui and gui:FindFirstChildOfClass("Frame")
	if not frame then
		return
	end
	local v = frame:FindFirstChild("VoltsText")
	local a = frame:FindFirstChild("AmpsText")
	local s = frame:FindFirstChild("StatusText")
	if v and v:IsA("TextLabel") then v.Text = voltsStr end
	if a and a:IsA("TextLabel") then a.Text = ampsStr end
	if s and s:IsA("TextLabel") then
		s.Text = statusStr
		if statusCol then s.TextColor3 = statusCol end
	end
end

function Workbench3D.UpdateMeterLCD(modeStr: string?, valueStr: string?)
	if valueStr == "—" then lastMeasurement=nil; meterReference=nil end
	if not MeterScreenPlate or not MeterScreenPlate:IsDescendantOf(require(script.Parent.WorkshopContext).Get()) then
		local ws = require(script.Parent.WorkshopContext).Get()
		local st = ws and ws:FindFirstChild("WorkbenchStation")
		MeterScreenPlate = st and st:FindFirstChild("MeterScreenPlate")
	end
	if not MeterScreenPlate then
		return
	end
	local gui = MeterScreenPlate:FindFirstChild("MeterDisplayGui")
	local frame = gui and gui:FindFirstChild("Frame")
	if not frame then
		return
	end
	local modeLbl = frame:FindFirstChild("ModeText")
	local valLbl = frame:FindFirstChild("ValueText")
	if modeLbl and modeLbl:IsA("TextLabel") and modeStr then
		modeLbl.Text = METER_LABELS[modeStr] or modeStr
	end
	if valLbl and valLbl:IsA("TextLabel") and valueStr then
		valLbl.Text = valueStr
	end
end

local function setStationLcdTemp(text: string, col: Color3?)
	if not stationLcdLabel or not stationLcdLabel:IsDescendantOf(require(script.Parent.WorkshopContext).Get()) then
		local fitted=Station and Station:FindFirstChild("FittedToolSet")
		local lcd=fitted and fitted:FindFirstChild("StationLCD",true)
		local tl=lcd and lcd:FindFirstChildOfClass("TextLabel")
		if tl then
			tl.TextScaled = true
			tl.TextWrapped = false
			stationLcdLabel = tl
		end
	end
	if stationLcdLabel then
		stationLcdLabel.Text = text
		if col then
			stationLcdLabel.TextColor3 = col
		end
	end
end

local function syncStationDeskVisual(toolId: string?, tempC: number?)
	resolveStationRefs()
	local id = toolId or "CheapIron"
	local cfg = Tools.List[id] or Tools.List.CheapIron
	local sp = if cfg.CanAdjustTemp
		then math.clamp(math.round((tonumber(tempC) or cfg.DefaultTempC) / 5) * 5, cfg.MinTempC, cfg.MaxTempC)
		else cfg.DefaultTempC
	local key = id .. ":" .. tostring(sp)
	if key ~= lastStationSyncKey then
		lastStationSyncKey = key
		DeskTools.Equip(id)
	end
	if not solderingPadId then
		local lcdCol = if id == "HotAirStation"
			then Color3.fromRGB(251, 191, 36)
			elseif id == "SolderStation" then Color3.fromRGB(34, 211, 238)
			else Color3.fromRGB(74, 222, 128)
		local lcdTxt = string.format("%d°C", sp)
		setStationLcdTemp(lcdTxt, lcdCol)
	end
end

local function computeOscilloscopeSignal(state: { [string]: any }?): (string, Color3, string, number, number)
	local board = state and state.activeBoard
	if not board then
		return "dc", Color3.fromRGB(74, 150, 134), "STANDBY · 0.0V DC", 0.04, 1.0
	end
	if board.tested and board.telemetry then
		local t = board.telemetry
		if t.isShort == true then
			return "ocp", Color3.fromRGB(244, 78, 78), "CH1 SHORT · 0.8V CC", 0.78, 2.6
		elseif (t.volts or 0) <= 0.1 or (lastTestResult and not lastTestResult.ok and lastTestResult.extra and (lastTestResult.extra.faultPadId or lastTestResult.extra.explodedSocketId)) then
			return "ocp", Color3.fromRGB(244, 78, 78), "CH1 OCP TRIP · 0.0V", 0.72, 2.4
		end
		local noisy = (board.quality == "Poor")
		if board.boardId == "AudioAmpHiFi" then
			if noisy then
				return "sin_noise", Color3.fromRGB(251, 191, 36), "CH1 1kHz · RIPPLE!", 0.62, 1.3
			end
			return "sin", Color3.fromRGB(52, 211, 153), "CH1 5.0V/ · 1kHz SIN", 0.68, 1.2
		else
			local fTag = if board.boardId == "GaN100W" then "120kHz" elseif board.boardId == "DroneFC" then "400Hz" else "50kHz"
			if noisy then
				return "pwm_noise", Color3.fromRGB(251, 191, 36), "CH1 " .. fTag .. " · DROOP!", 0.56, 1.8
			end
			return "pwm", Color3.fromRGB(34, 211, 238), "CH1 5.0V/ · " .. fTag .. " PWM", 0.68, 1.8
		end
	end
	if solderingPadId then
		return "sin_noise", Color3.fromRGB(108, 184, 218), "TIP LOAD · ACTIVE", 0.24, 2.2
	end
	if lastMeasurement then
		if meterMode == "Beep" then
			return "pwm", Color3.fromRGB(56, 189, 248), "PROBE · CONTINUITY", 0.42, 1.0
		elseif meterMode == "Ohm" then
			return "sin", Color3.fromRGB(56, 189, 248), "PROBE · IMPEDANCE", 0.28, 0.9
		end
		return "dc", Color3.fromRGB(52, 211, 153), "PROBE · DC RAIL", 0.36, 1.0
	end
	return "dc", Color3.fromRGB(82, 178, 156), "CH1 STBY · READY", 0.12, 1.0
end

local function initLiveOscilloscope()
	local ws = require(script.Parent.WorkshopContext).Get()
	local st = ws and ws:FindFirstChild("WorkbenchStation")
	local up = st and st:FindFirstChild("WorkbenchUpgrade")
	local scope = up and up:FindFirstChild("Oscilloscope")
	local plate = scope and scope:FindFirstChild("ScopeScreenPlate")
	local gui = plate and plate:FindFirstChild("ScopeGui")
	local frame = gui and gui:FindFirstChildOfClass("Frame")
	if not frame then
		return
	end
	if scopeReady and scopeHeaderLabel and scopeHeaderLabel:IsDescendantOf(plate) then
		return
	end
	frame:ClearAllChildren()
	table.clear(scopeDots)
	frame.BackgroundColor3 = Color3.fromRGB(7, 15, 14)
	frame.ClipsDescendants = true

	for _, yFrac in ipairs({ 0.32, 0.54, 0.76 }) do
		local hl = Instance.new("Frame")
		hl.Size = UDim2.new(1, -8, 0, 1)
		hl.Position = UDim2.new(0, 4, yFrac, 0)
		hl.BackgroundColor3 = Color3.fromRGB(22, 54, 48)
		hl.BackgroundTransparency = 0.35
		hl.BorderSizePixel = 0
		hl.ZIndex = 1
		hl.Parent = frame
	end
	for _, xFrac in ipairs({ 0.25, 0.5, 0.75 }) do
		local vl = Instance.new("Frame")
		vl.Size = UDim2.new(0, 1, 1, -22)
		vl.Position = UDim2.new(xFrac, 0, 0, 18)
		vl.BackgroundColor3 = Color3.fromRGB(22, 54, 48)
		vl.BackgroundTransparency = 0.35
		vl.BorderSizePixel = 0
		vl.ZIndex = 1
		vl.Parent = frame
	end

	local hdr = Instance.new("TextLabel")
	hdr.Name = "ScopeHeader"
	hdr.Size = UDim2.new(1, -10, 0, 16)
	hdr.Position = UDim2.fromOffset(6, 2)
	hdr.BackgroundTransparency = 1
	hdr.Font = UIKit.FontMono
	hdr.TextSize = 11
	hdr.TextColor3 = Color3.fromRGB(52, 211, 153)
	hdr.TextXAlignment = Enum.TextXAlignment.Left
	hdr.Text = "STANDBY · 0.0V DC"
	hdr.ZIndex = 3
	hdr.Parent = frame
	scopeHeaderLabel = hdr

	local dotCount = 24
	for i = 1, dotCount do
		local d = Instance.new("Frame")
		d.Name = "TraceDot_" .. tostring(i)
		d.Size = UDim2.new(1 / dotCount, 1, 0, 4)
		d.AnchorPoint = Vector2.new(0, 0.5)
		d.Position = UDim2.new((i - 1) / dotCount, 0, 0.54, 0)
		d.BackgroundColor3 = Color3.fromRGB(52, 211, 153)
		d.BorderSizePixel = 0
		d.ZIndex = 4
		d.Parent = frame
		table.insert(scopeDots, d)
	end
	scopeReady = true
end

local function updateOscilloscopeFrame(dt: number, state: { [string]: any }?)
	scopeTracePhase += dt * 4.5
	scopeAccum += dt
	if scopeAccum < 0.04 then
		return
	end
	scopeAccum = 0
	local kind, col, headerTxt, amp, freqMult = computeOscilloscopeSignal(state)
	ext.HUD.UpdateOscilloscope(dt, kind, col, headerTxt, amp, freqMult)
	initLiveOscilloscope()
	if not scopeReady or not scopeHeaderLabel or #scopeDots == 0 then
		return
	end

	scopeHeaderLabel.Text = headerTxt
	scopeHeaderLabel.TextColor3 = col

	local n = #scopeDots
	local centerY = 0.54
	local maxSwing = 0.28 * amp
	for i, dot in ipairs(scopeDots) do
		local x = (i / n) * math.pi * 2 * freqMult + scopeTracePhase
		local yVal = 0
		if kind == "sin" then
			yVal = math.sin(x)
		elseif kind == "sin_noise" then
			local raw = math.clamp(math.sin(x) * 1.28, -0.82, 0.82)
			local jitter = math.sin(x * 7.3 + scopeTracePhase * 2.1) * 0.22
			yVal = raw + jitter
		elseif kind == "pwm" then
			yVal = if math.sin(x) >= 0 then 0.85 else -0.85
		elseif kind == "pwm_noise" then
			local sq = if math.sin(x) >= 0 then 0.70 else -0.70
			local ring = math.sin(x * 5.7 + scopeTracePhase * 3.0) * 0.34
			yVal = sq + ring
		elseif kind == "ocp" then
			local pulseIdx = (math.floor(scopeTracePhase * 2.2) % n) + 1
			yVal = if i == pulseIdx then -0.95 elseif i == pulseIdx + 1 then 0.45 else -0.06
		else
			yVal = -0.35 * amp * 2 + math.sin(x * 2.1) * 0.08
		end
		local yPos = math.clamp(centerY - yVal * maxSwing, 0.22, 0.88)
		dot.Position = UDim2.new((i - 1) / n, 0, yPos, 0)
		dot.BackgroundColor3 = col
	end
end

local function emitSparksAt(worldPos: Vector3, heavySmoke: boolean?)
	ensureRuntimeFolders()
	if not fxFolder then
		return
	end
	local emitterPart = Instance.new("Part")
	emitterPart.Name = "SparkEmitter"
	emitterPart.Size = Vector3.new(0.1, 0.1, 0.1)
	emitterPart.Transparency = 1
	emitterPart.Anchored = true
	emitterPart.CanCollide = false
	emitterPart.Position = worldPos
	emitterPart.Parent = fxFolder
	SoundFX.Spark(emitterPart)

	local sparks = Instance.new("ParticleEmitter")
	sparks.Color = ColorSequence.new(Color3.fromRGB(255, 225, 110), Color3.fromRGB(255, 95, 20))
	sparks.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.08), NumberSequenceKeypoint.new(1, 0.0) })
	sparks.Lifetime = NumberRange.new(0.18, 0.42)
	sparks.Speed = NumberRange.new(2.0, 5.0)
	sparks.SpreadAngle = Vector2.new(75, 75)
	sparks.LightEmission = 1
	sparks.Enabled = false
	sparks.Parent = emitterPart
	sparks:Emit(24)

	if heavySmoke then
		local smoke = Instance.new("ParticleEmitter")
		smoke.Color = ColorSequence.new(Color3.fromRGB(55, 58, 64), Color3.fromRGB(160, 165, 175))
		smoke.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.15), NumberSequenceKeypoint.new(1, 0.55) })
		smoke.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.25), NumberSequenceKeypoint.new(1, 1) })
		smoke.Lifetime = NumberRange.new(0.8, 1.5)
		smoke.Speed = NumberRange.new(0.8, 1.8)
		smoke.SpreadAngle = Vector2.new(28, 28)
		smoke.Enabled = false
		smoke.Parent = emitterPart
		smoke:Emit(20)
	end

	task.delay(2.0, function()
		if emitterPart and emitterPart.Parent then
			emitterPart:Destroy()
		end
	end)
end

local function invoke(action: string, payload: { [string]: any }?)
	if busy or not sendRequest then
		return nil
	end
	StationMotion.Action(action)
	busy = true
	if action == "PlaceComponent" then seatingSocket = payload and payload.socketId end
	if action=="InstallCase" then seatingCover=true end
	local removing
	if boardFolder then
		if action=="RemoveComponent" and payload then removing=boardFolder:FindFirstChild("Placed_"..tostring(payload.socketId))
		elseif action=="PackFinishedBoard" or action=="DeliverOrder" or action=="DiscardBoard" then removing=boardFolder end
	end
	local moving=if removing and removing:IsA("Model") then removing:Clone() else nil
	local res = sendRequest(action, payload)
	if moving then
		if res and res.ok and fxFolder and TrayOrigin then
			moving.Parent=fxFolder
			StationMotion.Lift(moving,TrayOrigin.Position+Vector3.yAxis*.10)
		else moving:Destroy() end
	end
	if action=="InstallCase" and not (res and res.ok) then seatingCover=false end
	busy = false
	if action=="PlaceComponent" and not (res and res.ok) then seatingSocket=nil end

	if res then
		if res.extra then
			if res.extra.lcdMode or res.extra.lcdValue then
				Workbench3D.UpdateMeterLCD(res.extra.lcdMode or meterMode, res.extra.lcdValue or "---")
				local sample=res.extra
				local verdict
				if not res.ok then
					verdict="Смените режим"
					meterColor=modeColor
				elseif sample.bad~=nil then
					verdict=if sample.bad then "Вне нормы" else "В норме"
					meterColor=if sample.bad then faultColor else normalColor
				else
					verdict=if sample.jointOk then "Пайка исправна" else "Проверка пайки"
					meterColor=if sample.jointOk then normalColor elseif sample.jointOk==false then faultColor else modeColor
				end
				lastMeasurement=verdict.."   ·   "..(sample.target or tostring(payload and payload.padId or "Контакт")).."   "..(sample.lcdValue or "—")
				meterReference=sample.reference and sample.reference:gsub(" · Вне нормы$",""):gsub(" · В норме$","") or ""
				if meterReference~="" then lastMeasurement..="   /   "..meterReference end
				if res.extra.beep == true then
					SoundFX.Beep(true,0.12)
				end
			end
			if res.extra.explodedSocketId then
				local sockPart = socketHighlightParts[res.extra.explodedSocketId]
				if sockPart then
					emitSparksAt(sockPart.Position + Vector3.new(0, 0.15, 0), true)
				else
					SoundFX.Spark()
				end
			elseif res.extra.faultPadId then
				for _, p in ipairs(padClickParts) do
					if p:GetAttribute("PadId") == res.extra.faultPadId then
						emitSparksAt(p.Position + Vector3.new(0, 0.08, 0), true)
						break
					end
				end
			elseif res.extra.ledOk ~= nil then
				SoundFX.Beep(res.extra.ledOk == true)
			end
			if res.extra.outcome == "Bridged" or res.extra.outcome == "Burnt" then
				for _, p in ipairs(padClickParts) do
					if p:GetAttribute("PadId") == res.extra.padId then
						emitSparksAt(p.Position + Vector3.new(0, 0.06, 0), res.extra.outcome == "Burnt")
						break
					end
				end
			end
		end
		if action == "DeliverOrder" or action == "RefundComponent" then
			if res.ok then
				SoundFX.Cash()
			end
		end
		if action == "RunBoardPowerTest" then
			SoundFX.Relay()
			lastTestResult = res
		elseif action == "StartBoard" or action == "DiscardBoard" then
			lastTestResult = nil
		end
		if res.message and res.message ~= "" and pushToast and not (res.extra and res.extra.lcdValue) and not (action == "BeginSolderPad" and res.ok) then
			local col = if res.ok then UIKit.Theme.Green else UIKit.Theme.Red
			pushToast(res.message, col)
		end
		Workbench3D.Refresh()
	end
	return res
end

local function buildCursorIron(toolId: string?)
	ensureRuntimeFolders()
	if not cursorFolder then
		return
	end
	if cursorIronModel then
		cursorIronModel:Destroy()
		cursorIronModel = nil
	end
	cursorIronTip = nil
	cursorIronSmoke = nil

	local id = toolId or "CheapIron"
	lastBuiltToolId = id
	local style = (Tools.List[id] and Tools.List[id].VisualStyle) or "CheapIron"
	local assetName=DeskTools.Handpiece(id)

	local ironTmpl = ToolModels:FindFirstChild(assetName)
	if ironTmpl then
		local iron = cloneCleanModel(ironTmpl)
		if iron then
			iron.Name = "CursorSolderIron"
			for _, d in ipairs(iron:GetDescendants()) do
				if d:IsA("BasePart") then
					d.CastShadow = false
				end
			end
			local tip = iron:FindFirstChild("IronTip", true)
			if tip and tip:IsA("BasePart") then
				cursorIronTip = tip
				local smoke = Instance.new("ParticleEmitter")
				smoke.Name = "SolderSmoke"
				smoke.Color = if style == "HotAirStation"
					then ColorSequence.new(Color3.fromRGB(251, 211, 141), Color3.fromRGB(220, 228, 238))
					else ColorSequence.new(Color3.fromRGB(220, 228, 238))
				smoke.Size = if style == "HotAirStation"
					then NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.06), NumberSequenceKeypoint.new(1, 0.28) })
					else NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.04), NumberSequenceKeypoint.new(1, 0.22) })
				smoke.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.45), NumberSequenceKeypoint.new(1, 1) })
				smoke.Lifetime = if style == "HotAirStation" then NumberRange.new(0.45, 0.80) else NumberRange.new(0.5, 0.9)
				smoke.Speed = if style == "HotAirStation" then NumberRange.new(0.8, 1.5) else NumberRange.new(0.5, 1.1)
				smoke.Rate = if style == "HotAirStation" then 28 else 24
				smoke.SpreadAngle = if style == "HotAirStation" then Vector2.new(32, 32) else Vector2.new(20, 20)
				smoke.Enabled = false
				smoke.Parent = tip
				cursorIronSmoke = smoke
			end
			iron.Parent = cursorFolder
			cursorIronModel = iron
		end
	end
end

local function buildCursorTools()
	ensureRuntimeFolders()
	if not cursorFolder then
		return
	end
	for _, ch in ipairs(cursorFolder:GetChildren()) do
		ch:Destroy()
	end
	cursorIronModel = nil
	cursorIronTip = nil
	cursorIronSmoke = nil
	cursorHeldModel = nil
	cursorProbesModel = nil
	cursorSyringeModel = nil
	cursorScrewdriverModel = nil

	local st = getState and getState() or nil
	buildCursorIron((st and st.equippedTool) or "CheapIron")

	-- 2. Stylized 3D Multimeter Probes (Red + Black leads)
	local probes = Instance.new("Model")
	probes.Name = "CursorProbes"
	local function makeProbe(name: string, col: Color3, xOff: number)
		local body = Instance.new("Part")
		body.Name = name
		body.Size = Vector3.new(0.055, 0.55, 0.055)
		body.Color = col
		body.Material = Enum.Material.SmoothPlastic
		body.Anchored = true
		body.CanCollide = false
		body.CanTouch = false
		body.Position = Vector3.new(xOff, 0.30, 0)
		body.Parent = probes

		local needle = Instance.new("Part")
		needle.Name = name .. "_Tip"
		needle.Size = Vector3.new(0.02, 0.18, 0.02)
		needle.Color = Color3.fromRGB(225, 230, 238)
		needle.Material = Enum.Material.Metal
		needle.Anchored = true
		needle.CanCollide = false
		needle.CanTouch = false
		needle.Position = Vector3.new(xOff, 0.04, 0)
		needle.Parent = probes
		return body
	end
	local redProbe = makeProbe("RedProbe", Color3.fromRGB(220, 48, 48), 0.10)
	makeProbe("BlackProbe", Color3.fromRGB(36, 40, 48), -0.10)
	probes.PrimaryPart = redProbe
	probes.Parent = cursorFolder
	cursorProbesModel = probes

	-- 3. Flux Dropper Syringe
	local syringe = Instance.new("Model")
	syringe.Name = "CursorFluxSyringe"
	local tube = Instance.new("Part")
	tube.Name = "Tube"
	tube.Size = Vector3.new(0.08, 0.42, 0.08)
	tube.Color = Color3.fromRGB(245, 175, 45)
	tube.Material = Enum.Material.Glass
	tube.Transparency = 0.2
	tube.Anchored = true
	tube.CanCollide = false
	tube.CanTouch = false
	tube.Position = Vector3.new(0, 0.28, 0)
	tube.Parent = syringe

	local tipNeedle = Instance.new("Part")
	tipNeedle.Name = "Needle"
	tipNeedle.Size = Vector3.new(0.025, 0.16, 0.025)
	tipNeedle.Color = Color3.fromRGB(220, 224, 232)
	tipNeedle.Material = Enum.Material.Metal
	tipNeedle.Anchored = true
	tipNeedle.CanCollide = false
	tipNeedle.CanTouch = false
	tipNeedle.Position = Vector3.new(0, 0.05, 0)
	tipNeedle.Parent = syringe
	syringe.PrimaryPart = tube
	syringe.Parent = cursorFolder
	cursorSyringeModel = syringe

	local wick=ToolModels:FindFirstChild("DesolderWick")
	cursorWick=if wick then cloneCleanModel(wick) else nil
	if cursorWick then cursorWick.Parent=cursorFolder end
	-- 4. Precision Screwdriver (Blender v5 Sculpted Tool)
	local screwTmpl = ToolModels:FindFirstChild("PrecisionScrewdriver")
	if screwTmpl then
		local screw = cloneCleanModel(screwTmpl)
		if screw then
			screw.Name = "CursorScrewdriver"
			for _, d in ipairs(screw:GetDescendants()) do
				if d:IsA("BasePart") then
					d.CastShadow = false
				end
			end
			screw.Parent = cursorFolder
			cursorScrewdriverModel = screw
		end
	end
end

local function setModelVisible(m: Model?, visible: boolean)
	if not m then
		return
	end
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("BasePart") then
			if visible then
				local orig = d:GetAttribute("OrigTransp")
				d.Transparency = if orig ~= nil then orig else 0
			else
				if d:GetAttribute("OrigTransp") == nil then
					d:SetAttribute("OrigTransp", d.Transparency)
				end
				d.Transparency = 1
			end
		end
	end
end

local function rebuildHeldModel()
	if cursorHeldModel then
		cursorHeldModel:Destroy()
		cursorHeldModel = nil
	end
	if not heldPartUid or not heldItemId or not cursorFolder then
		return
	end
	local tmpl = ComponentModels:FindFirstChild(heldItemId)
	if not tmpl then
		return
	end
	local m = cloneCleanModel(tmpl)
	if not m then
		return
	end
	m:ScaleTo(tmpl:GetAttribute("WorldScale") or 1)
	m.Name = "HeldPreview"
	m.Parent = cursorFolder
	cursorHeldModel = m
end

local function dropHeldPart()
	heldPartUid = nil
	heldItemId = nil
	heldYaw = 0
	rebuildHeldModel()
end

local function findPartInState(state: { [string]: any }?, uid: string?): { [string]: any }?
	if not state or not uid then
		return nil
	end
	for _, p in ipairs(state.inventory or {}) do
		if p.uid == uid then
			return p
		end
	end
	return nil
end

local function renderPartActions(state: { [string]: any }?)
	if not partActionStrip then
		return
	end
	UIKit.ClearContent(partActionStrip)

	if not state then
		partActionStrip.Visible = false
		return
	end

	-- Priority: Pending customer complaint banner above dock
	if state.pendingComplaint then
		local comp = state.pendingComplaint
		partActionStrip.Visible = true
		UIKit.MakeLabel({
			Text = string.format("ПРЕТЕНЗИЯ (%s): %s", comp.clientName or "?", comp.reason or "Брак"),
			Size = UDim2.new(1, -360, 1, 0),
			TextColor3 = Color3.fromRGB(254, 202, 202),
			TextSize = 12,
			Font = UIKit.FontBold,
			LayoutOrder = 1,
			Parent = partActionStrip,
		})
		UIKit.MakeButton({
			Text = "Забрать на переделку",
			Size = UDim2.fromOffset(175, 28),
			BackgroundColor3 = UIKit.Theme.Accent,
			LayoutOrder = 2,
			OnClick = function()
				invoke("ResolveComplaint", { choice = "rework" })
			end,
			Parent = partActionStrip,
		})
		UIKit.MakeButton({
			Text = "Скидка 35%",
			Size = UDim2.fromOffset(105, 28),
			BackgroundColor3 = UIKit.Theme.Amber,
			TextColor3 = Color3.fromRGB(20, 20, 20),
			LayoutOrder = 3,
			OnClick = function()
				invoke("ResolveComplaint", { choice = "discount" })
			end,
			Parent = partActionStrip,
		})
		return
	end

	local sel = findPartInState(state, selectedPartUid)
	if not sel then
		partActionStrip.Visible = false
		return
	end

	local cfg = Components.List[sel.itemId] or {}
	local statusText = if not sel.inspected
		then string.format("%s — не проверена (ткните щупами [%s])", cfg.ShortName or sel.itemId, cfg.ExpectedMode or "V")
		elseif sel.isRock then "КАМЕНЬ от частника! Верните продавцу или выбросите."
		elseif sel.defect == "Short" then string.format("%s — КОРОТКОЕ ЗАМЫКАНИЕ (%s)", cfg.ShortName or sel.itemId, tostring(sel.readout))
		elseif sel.defect == "Partial" then string.format("%s — ЧАСТИЧНЫЙ БРАК (%s)", cfg.ShortName or sel.itemId, tostring(sel.readout))
		elseif sel.defect == "Full" then string.format("%s — ПОЛНЫЙ БРАК (%s)", cfg.ShortName or sel.itemId, tostring(sel.readout))
		else string.format("%s — Исправна (%s)", cfg.ShortName or sel.itemId, tostring(sel.readout))

	partActionStrip.Visible = true
	UIKit.MakeLabel({
		Text = statusText,
		Size = UDim2.new(1, -380, 1, 0),
		TextColor3 = if sel.defect == "None" or not sel.inspected then UIKit.Theme.Text else UIKit.Theme.Amber,
		TextSize = 12,
		Font = UIKit.FontBold,
		LayoutOrder = 1,
		Parent = partActionStrip,
	})

	if sel.inspected and sel.defect == "Partial" then
		UIKit.MakeButton({
			Text = "Починить",
			Size = UDim2.fromOffset(96, 28),
			BackgroundColor3 = UIKit.Theme.GreenDark,
			LayoutOrder = 2,
			OnClick = function()
				invoke("RepairComponent", { partUid = sel.uid })
			end,
			Parent = partActionStrip,
		})
	end
	if sel.inspected and sel.defect ~= "None" then
		UIKit.MakeButton({
			Text = string.format("Возврат %s", UIKit.FormatMoney(sel.paidPrice)),
			Size = UDim2.fromOffset(125, 28),
			BackgroundColor3 = UIKit.Theme.Accent,
			LayoutOrder = 3,
			OnClick = function()
				invoke("RefundComponent", { partUid = sel.uid })
			end,
			Parent = partActionStrip,
		})
	end
	UIKit.MakeButton({
		Text = "В утиль",
		Size = UDim2.fromOffset(88, 28),
		BackgroundColor3 = UIKit.Theme.RedDark,
		LayoutOrder = 4,
		OnClick = function()
			invoke("TrashComponent", { partUid = sel.uid })
			selectedPartUid = nil
		end,
		Parent = partActionStrip,
	})
end

local function seatPart(part, target)
	local path = Instance.new("CFrameValue")
	path.Name = "SeatAnimation"
	path.Value = target + Vector3.new(0, 0.18, 0)
	part:PivotTo(path.Value)
	path.Parent = part
	local motion = TweenService:Create(path, TweenInfo.new(0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Value = target })
	local move = path:GetPropertyChangedSignal("Value"):Connect(function()
		if part.Parent then part:PivotTo(path.Value) end
	end)
	motion.Completed:Once(function()
		move:Disconnect()
		path:Destroy()
	end)
	motion:Play()
end

local function animateScrewSeat(screwModel: Model, anchorCF: CFrame, off: Vector3)
	local aVal = Instance.new("NumberValue")
	aVal.Name = "ScrewSeatAnim"
	aVal.Value = 0
	aVal.Parent = screwModel
	local startY = off.Y + 0.090*scope.scale
	local endY = off.Y + 0.015*scope.scale
	screwModel:PivotTo(anchorCF * CFrame.new(off.X, startY, off.Z))
	local tw = TweenService:Create(aVal, TweenInfo.new(0.20, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Value = 1 })
	local conn = aVal:GetPropertyChangedSignal("Value"):Connect(function()
		if screwModel.Parent then
			local a = aVal.Value
			local y = startY + (endY - startY) * a
			screwModel:PivotTo(anchorCF * CFrame.new(off.X, y, off.Z) * CFrame.Angles(0, math.rad(a * 360), 0))
		end
	end)
	tw.Completed:Once(function()
		conn:Disconnect()
		aVal:Destroy()
	end)
	tw:Play()
end

local function rebuildScene3D(state: { [string]: any }?)
	ensureRuntimeFolders()
	if not trayFolder or not boardFolder then
		return
	end
	for _, ch in ipairs(trayFolder:GetChildren()) do
		ch:Destroy()
	end
	for _, ch in ipairs(boardFolder:GetChildren()) do
		ch:Destroy()
	end
	boardFolder:ScaleTo(1)
	boardFolder.WorldPivot=getBoardAnchorCFrame()
	scope.scale=1
	table.clear(trayClickParts)
	table.clear(padClickParts)
	table.clear(installedSocketParts)
	table.clear(socketHighlightParts)
	table.clear(screwClickParts)
local function clearPadTags()
	table.clear(padTagEntries)
	table.clear(padTagByHit)
	hoveredPadTag = nil
	hoveredPadTagCol = nil
	if padTagsLayer then
		for _, ch in ipairs(padTagsLayer:GetChildren()) do
			ch:Destroy()
		end
	end
end

	caseDropPart = nil
	padHoverRing = nil
	clearPadTags()
	pcbLedPart = nil
	pcbLedLight = nil

	if not state then
		return
	end

	-- 1. Build 3D Components in Magnetic Tray (6x6 compact grid inside perimeter, up to 36 parts)
	local cols = 6
	local occupied={}
	local function fitTray(width,depth)
		local cw=math.max(1,math.ceil((width+.018)/.275))
		local cd=math.max(1,math.ceil((depth+.018)/.285))
		for row=0,6-cd do for col=0,cols-cw do
			local clear=true
			for dz=0,cd-1 do for dx=0,cw-1 do if occupied[(row+dz)*cols+col+dx] then clear=false end end end
			if clear then
				for dz=0,cd-1 do for dx=0,cw-1 do occupied[(row+dz)*cols+col+dx]=true end end
				return col+(cw-1)/2,row+(cd-1)/2
			end
		end end
		return nil,nil
	end
	local stepX = 0.275
	local stepZ = 0.285
	local baseTrayCF = (TrayOrigin :: BasePart).CFrame * CFrame.new(-0.69, 0, -0.71)

	for i, part in ipairs(state.inventory or {}) do

		local modelName = if part.isRock then "Rock" else part.itemId
		local tmpl = ComponentModels:FindFirstChild(modelName)
		if tmpl then
			local m = cloneCleanModel(tmpl)
			if m then
				local sc = tmpl:GetAttribute("WorldScale") or TRAY_SCALE[modelName] or .50
				m:ScaleTo(sc)
				local _,bounds=m:GetBoundingBox()
				local col,row=fitTray(bounds.X,bounds.Z)
				if not col then m:Destroy();continue end
				local seatY = math.max(0.006, SEAT_Y_OFFSET[modelName] or 0.08) * sc
				local cellCF = baseTrayCF * CFrame.new(col * stepX, seatY, row * stepZ) * CFrame.Angles(0, math.rad(BASE_YAW_OFFSET[modelName] or 0), 0)
				m.Name = "TrayItem_" .. part.uid
				m:PivotTo(cellCF)
				m.Parent = trayFolder

				local hit = Instance.new("Part")
				hit.Name = "TrayHitbox"
				local bounds, size = m:GetBoundingBox()
				hit.Size = Vector3.new(
					math.max(size.X + 0.02, 0.15),
					math.max(size.Y + 0.02, 0.07),
					math.max(size.Z + 0.02, 0.15)
				)
				hit.Transparency = 1
				hit.Anchored = true
				hit.CanCollide = false
				hit.CanTouch = false
				hit.CFrame = bounds
				hit:SetAttribute("TrayPartUid", part.uid)
				hit:SetAttribute("ItemId", part.itemId)
				hit.Parent = m
				table.insert(trayClickParts, hit)

				local dot = Instance.new("Part")
				dot.Name = "StatusDot"
				dot.Shape = Enum.PartType.Cylinder
				dot.Size = Vector3.new(0.015, 0.044, 0.044)
				dot.Material = Enum.Material.Neon
				dot.Anchored = true
				dot.CanCollide = false
				dot.CFrame = baseTrayCF * CFrame.new(col * stepX + 0.095, 0.012, row * stepZ + 0.095) * CFrame.Angles(0, 0, math.rad(90))
				if not part.inspected then
					dot.Color = Color3.fromRGB(148, 163, 184)
				elseif part.defect == "None" then
					dot.Color = Color3.fromRGB(34, 197, 94)
				elseif part.defect == "Partial" then
					dot.Color = Color3.fromRGB(245, 158, 11)
				else
					dot.Color = Color3.fromRGB(239, 68, 68)
				end
				dot.Parent = m

				if heldPartUid == part.uid then
					setModelVisible(m, false)
				end
			end
		end
	end

	-- 2. Build 3D Active PCB & Sockets & Pads (OR empty Mat Drop Zone for dragging PCB directly!)
	local board = state.activeBoard
	if board then
		local boardCfg = Boards.List[board.boardId]
		if boardCfg then
			local anchorCF = getBoardAnchorCFrame()
			local pcbTmpl = ComponentModels:FindFirstChild(boardCfg.AssetName)
			scope.scale=if pcbTmpl then pcbTmpl:GetAttribute("WorldScale") or 1 else 1
			if pcbTmpl then
				local pcbModel = cloneCleanModel(pcbTmpl)
				if pcbModel then
					pcbModel.Name = "ActivePCB"
					pcbModel:PivotTo(anchorCF)
					pcbModel.Parent = boardFolder
				end
			end

			-- LED status indicator on board corner
			local led = Instance.new("Part")
			led.Name = "PCB_PowerLED"
			led.Shape = Enum.PartType.Ball
			led.Size = Vector3.new(0.09, 0.09, 0.09)
			led.Anchored = true
			led.CanCollide = false
			led.CFrame = anchorCF * CFrame.new(boardCfg.ScrewOffsets[2].X-.19, 0.065, boardCfg.ScrewOffsets[2].Z+.06)
			local pl = Instance.new("PointLight")
			pl.Range = 1.6
			pl.Shadows = false
			if not board.tested then
				led.Material = Enum.Material.Glass
				led.Color = Color3.fromRGB(60, 75, 65)
				pl.Brightness = 0
			elseif board.quality == "Poor" then
				led.Material = Enum.Material.Neon
				led.Color = Color3.fromRGB(239, 68, 68)
				pl.Color = led.Color
				pl.Brightness = 1.6
			else
				led.Material = Enum.Material.Neon
				led.Color = Color3.fromRGB(34, 240, 110)
				pl.Color = led.Color
				pl.Brightness = 2.0
			end
			pl.Parent = led
			led.Parent = boardFolder
			pcbLedPart = led
			pcbLedLight = pl

			-- Build sockets lookup from Registry for geometric Offsets
			local regSockets: { [string]: any } = {}
			for _, rs in ipairs(boardCfg.Sockets) do
				regSockets[rs.Id] = rs
			end
			local regPads: { [string]: any } = {}
			for _, rp in ipairs(boardCfg.SolderPads) do
				regPads[rp.Id] = rp
			end
			local isRepairBoard = board.repairOrderId ~= nil
			local socketLabelById: { [string]: string } = {}
			for _, sock in ipairs(board.sockets or {}) do
				socketLabelById[sock.id] = sock.label or tostring(sock.id)
			end

			for _, s in ipairs(board.sockets or {}) do
				local rs = regSockets[s.id]
				if rs then
					-- Socket ghost prism / click target
					local sockBox = Instance.new("Part")
					sockBox.Name = "Socket_" .. s.id
					sockBox.Size = rs.Size
					sockBox.Anchored = true
					sockBox.CanCollide = false
					sockBox.CanTouch = false
					local centerY = rs.Offset.Y + (rs.Size.Y * 0.5)
					sockBox.CFrame = anchorCF * CFrame.new(rs.Offset.X, centerY, rs.Offset.Z)
					sockBox.Material = Enum.Material.ForceField
					sockBox.Color = if s.placedPart then Color3.fromRGB(34, 197, 94) else Color3.fromRGB(56, 189, 248)
					sockBox.Transparency = if s.placedPart then 1.0 else 0.72
					sockBox:SetAttribute("SocketId", s.id)
					sockBox:SetAttribute("ExpectedComponentId", s.componentId)
					sockBox:SetAttribute("HasPlacedPart", s.placedPart ~= nil)
					sockBox.Parent = boardFolder
					socketHighlightParts[s.id] = sockBox
					table.insert(installedSocketParts, sockBox)

					-- Polarity silkscreen marker strip on PCB
					if rs.ExpectedYaw ~= nil then
						local mark = Instance.new("Part")
						mark.Name = "PolarityMark_" .. s.id
						mark.Anchored = true
						mark.CanCollide = false
						mark.Material = Enum.Material.SmoothPlastic
						if s.componentId == "Battery18650" then
							local xSide = if rs.ExpectedYaw == 0 then 0.38 else -0.38
							mark.Size = Vector3.new(0.06, 0.008, 0.18)
							mark.Color = Color3.fromRGB(220, 38, 38)
							mark.CFrame = anchorCF * CFrame.new(rs.Offset.X + xSide, 0.050, rs.Offset.Z)
						elseif s.componentId == "MosfetTO220" then
							local zSide = if rs.ExpectedYaw == 0 then -0.09 else 0.09
							mark.Size = Vector3.new(0.24, 0.008, 0.035)
							mark.Color = Color3.fromRGB(203, 213, 225)
							mark.CFrame = anchorCF * CFrame.new(rs.Offset.X, 0.050, rs.Offset.Z + zSide)
						elseif s.componentId == "GaNFet" then
							local xSide = if rs.ExpectedYaw == 0 then -0.14 else 0.14
							local zSide = if rs.ExpectedYaw == 0 then -0.14 else 0.14
							mark.Size = Vector3.new(0.055, 0.008, 0.055)
							mark.Color = Color3.fromRGB(251, 191, 36)
							mark.CFrame = anchorCF * CFrame.new(rs.Offset.X + xSide, 0.050, rs.Offset.Z + zSide)
						elseif s.componentId == "GyroIMU" then
							local xSide = if rs.ExpectedYaw == 0 then -0.15 else 0.15
							mark.Size = Vector3.new(0.045, 0.008, 0.18)
							mark.Color = Color3.fromRGB(241, 245, 249)
							mark.CFrame = anchorCF * CFrame.new(rs.Offset.X + xSide, 0.050, rs.Offset.Z)
						else
							-- Capacitor silver '-' stripe marker on expected side (0=left, 180=right)
							local xSide = if rs.ExpectedYaw == 0 then -0.14 else 0.14
							mark.Size = Vector3.new(0.05, 0.008, 0.18)
							mark.Color = Color3.fromRGB(226, 232, 240)
							mark.CFrame = anchorCF * CFrame.new(rs.Offset.X + xSide, 0.050, rs.Offset.Z)
						end
						mark.Parent = boardFolder
					end

					-- Placed 3D component inside socket
					if s.placedPart then
						local compId = s.placedPart.itemId
						local cTmpl = ComponentModels:FindFirstChild(compId)
						if cTmpl then
							local cm = cloneCleanModel(cTmpl)
							if cm then
								cm.Name = "Placed_" .. s.id
								local localScale=(cTmpl:GetAttribute("WorldScale") or scope.scale)/scope.scale
								cm:ScaleTo(localScale)
								local seatedBounds,seatedSize=cm:GetBoundingBox()
								local seatY=seatedSize.Y*.5-cm:GetPivot():PointToObjectSpace(seatedBounds.Position).Y
								local baseYaw = BASE_YAW_OFFSET[compId] or 0
								local target = anchorCF
									* CFrame.new(rs.Offset.X, rs.Offset.Y + seatY, rs.Offset.Z)
									* CFrame.Angles(0, math.rad(baseYaw + (s.yawDeg or 0)), 0)
								cm:PivotTo(target)
								cm.Parent = boardFolder
								local bounds, size = cm:GetBoundingBox()
								sockBox.CFrame = bounds
								sockBox.Size = size + Vector3.new(0.02, 0.02, 0.02)
								if s.id == seatingSocket then seatingSocket=nil;task.defer(function() if cm.Parent then seatPart(cm,cm:GetPivot()) end end) end

								-- Subtle 3D physical defect clues on faulty components + Short thermal shimmer
								local pDef = s.placedPart.defect
								if compId == "Capacitor" and (pDef == "Full" or pDef == "Partial" or pDef == "Short") then
									local bulge = Instance.new("Part")
									bulge.Name = "CapBulge_" .. s.id
									bulge.Shape = Enum.PartType.Ball
									bulge.Size = Vector3.new(0.16, 0.05, 0.16)
									bulge.Material = Enum.Material.Metal
									bulge.Color = Color3.fromRGB(192, 198, 208)
									bulge.Anchored = true
									bulge.CanCollide = false
									bulge.CanTouch = false
									bulge.Position = bounds.Position + Vector3.new(0, size.Y * 0.5 + 0.004, 0)
									bulge.Parent = cm

									local crust = Instance.new("Part")
									crust.Name = "CapCrust_" .. s.id
									crust.Size = Vector3.new(0.07, 0.014, 0.07)
									crust.Material = Enum.Material.Slate
									crust.Color = Color3.fromRGB(115, 78, 42)
									crust.Anchored = true
									crust.CanCollide = false
									crust.CanTouch = false
									crust.Position = bounds.Position + Vector3.new(0.02, size.Y * 0.5 + 0.022, -0.01)
									crust.Parent = cm
								elseif (compId == "ControllerIC" or compId == "GaNFet" or compId == "MosfetTO220" or compId == "GyroIMU") and (pDef == "Short" or pDef == "Full") then
									local blister = Instance.new("Part")
									blister.Name = "ThermalBlister_" .. s.id
									blister.Size = Vector3.new(0.08, 0.012, 0.08)
									blister.Material = Enum.Material.Slate
									blister.Color = Color3.fromRGB(28, 22, 20)
									blister.Anchored = true
									blister.CanCollide = false
									blister.CanTouch = false
									blister.CFrame = CFrame.new(bounds.Position + Vector3.new(0.02, size.Y * 0.5 + 0.002, 0.01)) * CFrame.Angles(0, 0.4, 0)
									blister.Parent = cm
								elseif compId == "SMDFuse" and (pDef == "Full" or pDef == "Short") then
									local fuseBurn = Instance.new("Part")
									fuseBurn.Name = "FuseBlown_" .. s.id
									fuseBurn.Size = Vector3.new(0.12, 0.020, 0.09)
									fuseBurn.Material = Enum.Material.Slate
									fuseBurn.Color = Color3.fromRGB(45, 38, 34)
									fuseBurn.Anchored = true
									fuseBurn.CanCollide = false
									fuseBurn.CanTouch = false
									fuseBurn.Position = bounds.Position + Vector3.new(0, size.Y * 0.5 + 0.002, 0)
									fuseBurn.Parent = cm
								end

								if board.tested and board.telemetry and board.telemetry.isShort and board.telemetry.shortSocketId == s.id then
									local shNode = Instance.new("Part")
									shNode.Name = "ShortHeatNode_" .. s.id
									shNode.Size = Vector3.new(0.05, 0.05, 0.05)
									shNode.Transparency = 1
									shNode.Anchored = true
									shNode.CanCollide = false
									shNode.CanTouch = false
									shNode.Position = bounds.Position + Vector3.new(0, size.Y * 0.5 + 0.02, 0)
									shNode.Parent = cm

									local shimmer = Instance.new("ParticleEmitter")
									shimmer.Name = "ShortHeatShimmer"
									shimmer.Color = ColorSequence.new(Color3.fromRGB(251, 146, 60), Color3.fromRGB(239, 68, 68))
									shimmer.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.08), NumberSequenceKeypoint.new(1, 0.26) })
									shimmer.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(1, 1) })
									shimmer.Lifetime = NumberRange.new(0.6, 1.1)
									shimmer.Speed = NumberRange.new(0.3, 0.6)
									shimmer.Rate = 18
									shimmer.SpreadAngle = Vector2.new(25, 25)
									shimmer.LightEmission = 0.6
									shimmer.Parent = shNode

									local glow = Instance.new("PointLight")
									glow.Color = Color3.fromRGB(255, 95, 45)
									glow.Brightness = 0.7
									glow.Range = 0.9
									glow.Shadows = false
									glow.Parent = shNode
								end
							end
						end
					end
				end
			end

			local hoverRing = Instance.new("Part")
			hoverRing.Name = "PadHoverRing"
			hoverRing.Shape = Enum.PartType.Cylinder
			hoverRing.Size = Vector3.new(0.004, 0.156, 0.156)
			hoverRing.Material = Enum.Material.Neon
			hoverRing.Color = UIKit.Theme.Amber
			hoverRing.Transparency = 1
			hoverRing.Anchored = true
			hoverRing.CanCollide = false
			hoverRing.CanTouch = false
			hoverRing.Parent = boardFolder
			padHoverRing = hoverRing

			for _, pd in ipairs(board.pads or {}) do
				local rp = regPads[pd.id]
				if rp then
					-- Realistic slim ENIG annular gold pad + drill barrel + central nickel lead stub
					local padBase = Instance.new("Part")
					padBase.Name = "Pad_" .. pd.id
					padBase.Shape = Enum.PartType.Cylinder
					padBase.Size = Vector3.new(0.008, 0.112, 0.112)
					padBase.Material = Enum.Material.Metal
					padBase.Reflectance = 0.25
					padBase.Color = Color3.fromRGB(224, 184, 72)
					padBase.Anchored = true
					padBase.CanCollide = false
					padBase.CFrame = anchorCF * CFrame.new(rp.Offset.X, 0.050, rp.Offset.Z) * CFrame.Angles(0, 0, math.rad(90))
					padBase.Parent = boardFolder

					local padHole = Instance.new("Part")
					padHole.Name = "PadHole_" .. pd.id
					padHole.Shape = Enum.PartType.Cylinder
					padHole.Size = Vector3.new(0.009, 0.048, 0.048)
					padHole.Material = Enum.Material.SmoothPlastic
					padHole.Color = Color3.fromRGB(20, 26, 22)
					padHole.Anchored = true
					padHole.CanCollide = false
					padHole.CFrame = anchorCF * CFrame.new(rp.Offset.X, 0.0505, rp.Offset.Z) * CFrame.Angles(0, 0, math.rad(90))
					padHole.Parent = boardFolder

					local padPin = Instance.new("Part")
					padPin.Name = "PadPin_" .. pd.id
					padPin.Shape = Enum.PartType.Cylinder
					padPin.Size = Vector3.new(0.022, 0.026, 0.026)
					padPin.Material = Enum.Material.Metal
					padPin.Reflectance = 0.35
					padPin.Color = Color3.fromRGB(215, 222, 232)
					padPin.Anchored = true
					padPin.CanCollide = false
					padPin.CFrame = anchorCF * CFrame.new(rp.Offset.X, 0.056, rp.Offset.Z) * CFrame.Angles(0, 0, math.rad(90))
					padPin.Parent = boardFolder

					if pd.state == "Lifted" then
						padBase.Material = Enum.Material.Slate
						padBase.Reflectance = 0
						padBase.Color = Color3.fromRGB(92, 82, 58)
						padPin.Transparency = 1

						local crater = Instance.new("Part")
						crater.Name = "PadLiftedCrater_" .. pd.id
						crater.Shape = Enum.PartType.Cylinder
						crater.Size = Vector3.new(0.012, 0.125, 0.125)
						crater.Material = Enum.Material.Slate
						crater.Color = Color3.fromRGB(48, 42, 32)
						crater.Anchored = true
						crater.CanCollide = false
						crater.CFrame = anchorCF * CFrame.new(rp.Offset.X, 0.0508, rp.Offset.Z) * CFrame.Angles(0, 0, math.rad(90))
						crater.Parent = boardFolder

						local flake = Instance.new("Part")
						flake.Name = "PadLiftedFlake_" .. pd.id
						flake.Size = Vector3.new(0.05, 0.012, 0.025)
						flake.Material = Enum.Material.Metal
						flake.Color = Color3.fromRGB(196, 128, 52)
						flake.Anchored = true
						flake.CanCollide = false
						flake.CFrame = anchorCF * CFrame.new(rp.Offset.X + 0.04, 0.058, rp.Offset.Z - 0.02) * CFrame.Angles(0.25, 0.5, -0.3)
						flake.Parent = boardFolder
					end

					if pd.hasJumper == true then
						local rsOwner = regSockets[pd.socketId]
						local dirVec = if rsOwner then Vector3.new(rsOwner.Offset.X - rp.Offset.X, 0, rsOwner.Offset.Z - rp.Offset.Z) else Vector3.new(0.18, 0, 0)
						local dist = dirVec.Magnitude
						local clampedLen = math.clamp(if dist > 0.01 then dist * 0.65 else 0.18, 0.10, 0.22)
						local unitDir = if dist > 0.001 then dirVec.Unit else Vector3.new(1, 0, 0)
						local pA = anchorCF * Vector3.new(rp.Offset.X, 0.057, rp.Offset.Z)
						local pB = anchorCF * Vector3.new(rp.Offset.X + unitDir.X * clampedLen, 0.057, rp.Offset.Z + unitDir.Z * clampedLen)

						local wire = Instance.new("Part")
						wire.Name = "JumperWire_" .. pd.id
						wire.Size = Vector3.new(0.014, 0.010, (pB - pA).Magnitude)
						wire.Material = Enum.Material.Metal
						wire.Color = Color3.fromRGB(217, 119, 6)
						wire.Anchored = true
						wire.CanCollide = false
						wire.CFrame = CFrame.lookAt((pA + pB) * 0.5, pB)
						wire.Parent = boardFolder

						local uvDot = Instance.new("Part")
						uvDot.Name = "JumperUVMask_" .. pd.id
						uvDot.Shape = Enum.PartType.Ball
						uvDot.Size = Vector3.new(0.036, 0.018, 0.036)
						uvDot.Material = Enum.Material.Glass
						uvDot.Color = Color3.fromRGB(34, 197, 94)
						uvDot.Anchored = true
						uvDot.CanCollide = false
						uvDot.Position = pB
						uvDot.Parent = boardFolder
					end

					-- Flux drop visual
					if pd.hasFlux and (pd.state == "Empty" or pd.state == "Cold") then
						local flux = Instance.new("Part")
						flux.Name = "FluxDrop_" .. pd.id
						flux.Shape = Enum.PartType.Ball
						flux.Size = Vector3.new(0.105, 0.020, 0.105)
						flux.Material = Enum.Material.Glass
						flux.Color = Color3.fromRGB(245, 165, 32)
						flux.Transparency = 0.25
						flux.Anchored = true
						flux.CanCollide = false
						flux.CFrame = anchorCF * CFrame.new(rp.Offset.X, 0.056, rp.Offset.Z)
						flux.Parent = boardFolder
					end

					-- Solder dome visual according to pd.state
					if pd.state == "Clean" then
						local dome = Instance.new("Part")
						dome.Name = "SolderClean_" .. pd.id
						dome.Shape = Enum.PartType.Ball
						dome.Size = Vector3.new(0.108, 0.044, 0.108)
						dome.Material = Enum.Material.Metal
						dome.Reflectance = 0.55
						dome.Color = Color3.fromRGB(232, 238, 245)
						dome.Anchored = true
						dome.CanCollide = false
						dome.CFrame = anchorCF * CFrame.new(rp.Offset.X, 0.062, rp.Offset.Z)
						dome.Parent = boardFolder
					elseif pd.state == "Cold" then
						local blob = Instance.new("Part")
						blob.Name = "SolderCold_" .. pd.id
						blob.Size = Vector3.new(0.115, 0.055, 0.095)
						blob.Material = Enum.Material.Slate
						blob.Color = Color3.fromRGB(130, 134, 142)
						blob.Anchored = true
						blob.CanCollide = false
						blob.CFrame = anchorCF * CFrame.new(rp.Offset.X, 0.064, rp.Offset.Z) * CFrame.Angles(0, 0.4, 0.2)
						blob.Parent = boardFolder
					elseif pd.state == "Bridged" then
						local bridge = Instance.new("Part")
						bridge.Name = "SolderBridge_" .. pd.id
						bridge.Size = Vector3.new(0.19, 0.042, 0.135)
						bridge.Material = Enum.Material.Metal
						bridge.Color = Color3.fromRGB(185, 192, 204)
						bridge.Anchored = true
						bridge.CanCollide = false
						bridge.CFrame = anchorCF * CFrame.new(rp.Offset.X, 0.060, rp.Offset.Z) * CFrame.Angles(0, 0.5, 0)
						bridge.Parent = boardFolder
					elseif pd.state == "Burnt" then
						local char = Instance.new("Part")
						char.Name = "SolderBurnt_" .. pd.id
						char.Shape = Enum.PartType.Cylinder
						char.Size = Vector3.new(0.014, 0.17, 0.17)
						char.Material = Enum.Material.Slate
						char.Color = Color3.fromRGB(24, 18, 16)
						char.Anchored = true
						char.CanCollide = false
						char.CFrame = anchorCF * CFrame.new(rp.Offset.X, 0.052, rp.Offset.Z) * CFrame.Angles(0, 0, math.rad(90))
						char.Parent = boardFolder
					end

					-- Flattened zero-parallax click hitbox aligned directly on gold pad
					local hit = Instance.new("Part")
					hit.Name = "PadHit_" .. pd.id
					local hitSpan = if pd.state == "Bridged"
						then 0.19
						elseif pd.state == "Burnt" then 0.17
						elseif pd.state == "Lifted" then 0.15
						elseif pd.state == "Cold" then 0.13
						else 0.12
					hit.Size = Vector3.new(hitSpan, 0.006, hitSpan)
					hit.Transparency = 1
					hit.Anchored = true
					hit.CanCollide = false
					hit.CanTouch = false
					hit.CFrame = anchorCF * CFrame.new(rp.Offset.X, 0.055, rp.Offset.Z)
					hit:SetAttribute("PadId", pd.id)
					hit:SetAttribute("PadLabel", pd.label)
					hit:SetAttribute("PadState", pd.state)
					hit:SetAttribute("MeasuredState", pd.measuredState or "")
					hit:SetAttribute("IsRepair", isRepairBoard)
					hit:SetAttribute("HasFlux", pd.hasFlux == true)
					hit:SetAttribute("HasJumper", pd.hasJumper == true)
					hit:SetAttribute("SocketId", pd.socketId)
					hit:SetAttribute("OwnerName", socketLabelById[pd.socketId] or "")
					hit.Parent = boardFolder
					table.insert(padClickParts, hit)

					if padTagsLayer then
						local unprobedRepair = isRepairBoard
							and (pd.measuredState or "") == ""
							and pd.state ~= "Empty"
							and pd.state ~= "Bridged"
							and pd.state ~= "Burnt"
							and pd.state ~= "Lifted"
						local tagTextCol = if unprobedRepair
							then Color3.fromRGB(220, 226, 236)
							elseif pd.state == "Clean" then UIKit.Theme.Green
							elseif pd.state == "Bridged" or pd.state == "Burnt" or pd.state == "Lifted" then UIKit.Theme.Red
							elseif pd.state == "Cold" then UIKit.Theme.Amber
							else Color3.fromRGB(220, 226, 236)
						local tl = Instance.new("TextLabel")
						tl.Name = "PadTag_" .. pd.id
						tl.AnchorPoint = Vector2.new(0.5, 1)
						tl.Size = UDim2.fromOffset(40, 14)
						tl.BackgroundTransparency = 0.28
						tl.BackgroundColor3 = Color3.fromRGB(16, 20, 28)
						tl.TextColor3 = tagTextCol
						tl.Font = UIKit.FontMono
						tl.TextSize = 9
						tl.Text = pd.label
						tl.BorderSizePixel = 0
						tl.Active = false
						tl.ZIndex = 1
						tl.Visible = false
						tl.Parent = padTagsLayer
						UIKit.AddCorner(tl, 4)
						local tagStroke = Instance.new("UIStroke")
						tagStroke.Name = "TagStroke"
						tagStroke.Thickness = 1
						tagStroke.Transparency = 0.72
						tagStroke.Color = Color3.fromRGB(90, 100, 120)
						tagStroke.Parent = tl
						local entry: PadTagEntry = { hit = hit, label = tl, stroke = tagStroke }
						table.insert(padTagEntries, entry)
						padTagByHit[hit] = entry
					end
				end
			end

			-- 3. Case assembly + 4 clickable 3D screws (for crafted non-repair boards)
			if board.caseInstalled and not isRepairBoard and boardCfg.CaseComponentId then
				local caseTmpl = ComponentModels:FindFirstChild(boardCfg.CaseComponentId)
				if caseTmpl then
					local caseModel = cloneCleanModel(caseTmpl)
					if caseModel then
						caseModel.Name = "PlacedCase"
						caseModel:PivotTo(anchorCF)
						caseModel.Parent = boardFolder
						if seatingCover then
							seatingCover=false
							local cover=caseModel:FindFirstChild("EnclosureCover")
							if cover and cover:IsA("Model") then task.defer(function() if cover.Parent then seatPart(cover,cover:GetPivot()) end end) end
						end
					end
				end
				for i, mount in ipairs(boardCfg.ScrewOffsets or {}) do
					local off=Vector3.new(mount.X,(caseTmpl and caseTmpl:GetAttribute("ScrewSeatY")) or mount.Y,mount.Z)
					local tightened = (board.screws ~= nil and board.screws[i] == true)
					local screwY = if tightened then off.Y + 0.015 else off.Y + 0.090
					local screwModel = Instance.new("Model")
					screwModel.Name = "Screw_" .. tostring(i)

					local head = Instance.new("Part")
					head.Name = "ScrewHead"
					head.Shape = Enum.PartType.Cylinder
					head.Size = Vector3.new(0.034, 0.115, 0.115)
					head.Material = Enum.Material.Metal
					head.Reflectance = 0.45
					head.Color = if tightened then Color3.fromRGB(203, 213, 225) else Color3.fromRGB(245, 195, 70)
					head.Anchored = true
					head.CanCollide = false
					head.CanTouch = false
					head.CFrame = anchorCF * CFrame.new(off.X, screwY, off.Z) * CFrame.Angles(0, 0, math.rad(90))
					head.Parent = screwModel

					if not tightened then
						local shaft=Instance.new("Part")
						shaft.Name="ScrewShank"
						shaft.Shape=Enum.PartType.Cylinder
						shaft.Size=Vector3.new(.09,.050,.050)
						shaft.Color=Color3.fromRGB(101,108,117)
						shaft.Material=Enum.Material.Metal
						shaft.Anchored=true
						shaft.CanCollide=false
						shaft.CanQuery=false
						shaft.CFrame=head.CFrame*CFrame.new(-.058,0,0)
						shaft.Parent=screwModel
					end

					local slotA = Instance.new("Part")
					slotA.Name = "SlotA"
					slotA.Size = Vector3.new(0.075, 0.008, 0.018)
					slotA.Material = Enum.Material.SmoothPlastic
					slotA.Color = Color3.fromRGB(20, 24, 30)
					slotA.Anchored = true
					slotA.CanCollide = false
					slotA.CanTouch = false
					slotA.CFrame = anchorCF * CFrame.new(off.X, screwY + 0.016, off.Z)
					slotA.Parent = screwModel

					local slotB = Instance.new("Part")
					slotB.Name = "SlotB"
					slotB.Size = Vector3.new(0.018, 0.008, 0.075)
					slotB.Material = Enum.Material.SmoothPlastic
					slotB.Color = Color3.fromRGB(20, 24, 30)
					slotB.Anchored = true
					slotB.CanCollide = false
					slotB.CanTouch = false
					slotB.CFrame = anchorCF * CFrame.new(off.X, screwY + 0.016, off.Z)
					slotB.Parent = screwModel

					screwModel.PrimaryPart = head
					screwModel.Parent = boardFolder
					if i == seatingScrewIndex and tightened then
						task.defer(function() if screwModel.Parent then animateScrewSeat(screwModel,anchorCF,off*scope.scale) end end)
					end

					if not tightened then
						local ring = Instance.new("Part")
						ring.Name = "ScrewRing_" .. tostring(i)
						ring.Shape = Enum.PartType.Cylinder
						ring.Size = Vector3.new(0.008, 0.165, 0.165)
						ring.Material = Enum.Material.Neon
						ring.Color = UIKit.Theme.Amber
						ring.Transparency = 0.25
						ring.Anchored = true
						ring.CanCollide = false
						ring.CanTouch = false
						ring.CFrame = anchorCF * CFrame.new(off.X, off.Y + 0.005, off.Z) * CFrame.Angles(0, 0, math.rad(90))
						ring.Parent = boardFolder
					end

					local sHit = Instance.new("Part")
					sHit.Name = "ScrewHit_" .. tostring(i)
					sHit.Size = Vector3.new(0.24, 0.18, 0.24)
					sHit.Transparency = 1
					sHit.Anchored = true
					sHit.CanCollide = false
					sHit.CanTouch = false
					sHit.CFrame = anchorCF * CFrame.new(off.X, off.Y + 0.05, off.Z)
					sHit:SetAttribute("ScrewIndex", i)
					sHit:SetAttribute("Tightened", tightened)
					sHit.Parent = boardFolder
					table.insert(screwClickParts, sHit)
				end
			elseif board.tested and board.quality ~= "Poor" and not board.caseInstalled and not isRepairBoard then
				local cDrop = Instance.new("Part")
				cDrop.Name = "CaseDropZone"
				cDrop.Size = Vector3.new(2.55, 0.45, 1.65)
				cDrop.Anchored = true
				cDrop.CanCollide = false
				cDrop.CanTouch = false
				cDrop.Material = Enum.Material.ForceField
				cDrop.Color = UIKit.Theme.Green
				cDrop.Transparency = if (heldPartUid and isCaseItem(heldItemId)) then 0.72 else 1.0
				cDrop.CFrame = anchorCF * CFrame.new(0, 0.22, 0)
				cDrop:SetAttribute("CaseDrop", true)
				cDrop.Parent = boardFolder
				caseDropPart = cDrop
			end
			boardFolder:ScaleTo(scope.scale)
		end
	end
end

ext.marker = require(script.Parent.WorkbenchMarker)
ext.firstCue = require(script.Parent.FirstBenchCue)
function Workbench3D.GetFirstCue(state, help)
	local matFace = Station and Station:FindFirstChild("ServiceMat") and Station.ServiceMat:FindFirstChild("WorkFace")
	local title, detail, target = ext.firstCue.resolve(state, heldItemId, mat.mode or (heldItemId and PCB_TO_BOARD_ID[heldItemId]), trayClickParts, socketHighlightParts, matFace, Components.List, help)
	local button
	local board = state and state.activeBoard
	if state and state.firstOrder=="active" and state.activeOrder and board and board.boardId==state.activeOrder.boardId and not title then
		local allPlaced = true
		for _, slot in board.sockets or {} do
			if not slot.placedPart or slot.polarityOk == false then allPlaced=false; break end
		end
		if allPlaced and board.caseInstalled and not board.cased then
			for _, hit in screwClickParts do
				if not hit:GetAttribute("Tightened") then
					if toolMode=="Screwdriver" then target=hit else button=dockButtons.Screwdriver end
					title=if toolMode=="Screwdriver" then "Затяните винт в рамке" else "Возьмите отвёртку"
					detail=if toolMode=="Screwdriver" then "Нажмите на винт. Рамка перейдёт к следующему." else "Выберите «Отвёртка» в панели инструментов, чтобы закрепить корпус."
					break
				end
			end
		elseif allPlaced and (not board.tested or board.quality=="Poor") then
			local nextPad
			for _,pad in board.pads or {} do
				if pad.state=="Bridged" or pad.state=="Burnt" then nextPad=pad; break end
				if not nextPad and pad.state~="Clean" and (pad.state~="Cold" or board.quality=="Poor") then nextPad=pad end
			end
			if nextPad then
				local clean=nextPad.state=="Bridged" or nextPad.state=="Burnt"
				local correct=toolMode==(if clean then "Braid" else "Iron")
				title=if not correct then (if clean then "Возьмите оплётку" else "Возьмите паяльник") else (if clean then "Очистите контакт " else "Пропаяйте контакт ")..tostring(nextPad.label or nextPad.id)
				detail=if not correct then (if clean then "Выберите «Оплётка», чтобы убрать повреждённый припой." else "Выберите «Паяльник» на панели. Им вы соедините детали с платой.") elseif clean then "Нажмите на контакт в рамке. После очистки его можно пропаять снова." else "Удерживайте контакт в рамке. Отпустите, когда индикатор покажет «Расплав»."
				if correct then
					for _,hit in padClickParts do if hit:GetAttribute("PadId")==nextPad.id then target=hit; break end end
				else button=dockButtons[if clean then "Braid" else "Iron"] end
			end
		end
	end
	if board and state.activeOrder and state.activeOrder.kind=="Repair" and board.repairOrderId==state.activeOrder.id then
		local mode,id
		title,detail,mode,id=RepairBenchGuide.step(board,state.inventory or {},heldPartUid)
		if mode=="Test" then button=testPowerBtn
		elseif mode and dockButtons[mode] and toolMode~=mode then button=dockButtons[mode]
		elseif id then
			target=socketHighlightParts[id]
			if not target then
				for _,hit in padClickParts do if hit:GetAttribute("PadId")==id then target=hit; break end end
			end
			if not target then
				for _,hit in trayClickParts do if hit:GetAttribute("TrayPartUid")==id then target=hit; break end end
			end
		end
	end
	ext.guidePart=target
	if ext.guideFrame and not target then ext.guideFrame.Visible=false end
	if button and not ext.guideStroke then
		ext.guideStroke=Instance.new("UIStroke")
		ext.guideStroke.ApplyStrokeMode=Enum.ApplyStrokeMode.Border
		ext.guideStroke.Color=Color3.fromRGB(255,224,130)
		ext.guideStroke.Thickness=3
	end
	if ext.guideStroke then ext.guideStroke.Parent=button end
	return title, detail
end

local function updateDockUI(state: { [string]: any }?)
	if mat.mode and toolMode~="Hands" then
		mat.cancel()
		if boardFolder then boardFolder:PivotTo(getBoardAnchorCFrame()) end
	end
	if scope.refreshTray then scope.refreshTray(state) end
	for modeKey, btn in pairs(dockButtons) do
		local active = (toolMode == modeKey)
		btn.BackgroundColor3 = if active then UIKit.Theme.Primary else UIKit.Theme.Card
		btn.TextColor3 = UIKit.Theme.Text
	end
	for mKey, btn in pairs(meterSubButtons) do
		local active = if autoMeter then mKey=="Auto" else meterMode==mKey
		btn.Visible = toolMode=="Meter" and (mKey~="Auto" or (state~=nil and state.activeBoard~=nil and state.activeBoard.repairOrderId~=nil))
		btn.BackgroundColor3 = if active then UIKit.Theme.Accent else UIKit.Theme.PanelAlt
		btn.TextColor3 = if active then UIKit.Theme.Text else UIKit.Theme.Muted
	end

	local board = state and state.activeBoard
	local order = state and state.activeOrder
	local hasOrder = order ~= nil
	local targetBoard = (order and order.boardId) or "Powerbank20k"
	local targetPCB = Boards.List[targetBoard] and Boards.List[targetBoard].BoardComponentId
	local trayHasPCB = false
	local trayHasRequiredPCB = false
	local targetCaseId = board and Boards.List[board.boardId] and Boards.List[board.boardId].CaseComponentId
	local trayHasCase = false
	for _, p in ipairs((state and state.inventory) or {}) do
		if p.itemId and PCB_TO_BOARD_ID[p.itemId] and not p.isRock then
			trayHasPCB = true
			if p.itemId == targetPCB then trayHasRequiredPCB = true end
		elseif targetCaseId and p.itemId == targetCaseId and not p.isRock and p.defect ~= "Full" then
			trayHasCase = true
		end
	end

	if startBoardBtn then
		startBoardBtn.Visible=true
		local guideStart = state and state.firstOrder == "active" and order and not board and not mat.mode and trayHasRequiredPCB
		startBoardBtn.BackgroundColor3 = if guideStart then UIKit.Theme.Amber else UIKit.Theme.GreenDark
		startBoardBtn.TextColor3 = if guideStart then UIKit.Theme.Bg else UIKit.Theme.Text
		local price = 4 + ((Boards.List[targetBoard] and Boards.List[targetBoard].ConsumablesCost) or 2)
		startBoardBtn.Text = if mat.mode then "Отмена укладки" elseif board then "Переложить плату" elseif trayHasRequiredPCB then "Положить PCB" else string.format("Купить PCB · $%d", price)
	end
	if testPowerBtn then
		testPowerBtn.Visible = (board ~= nil and not board.caseInstalled)
	end
	local screwDone = 0
	if board and board.screws then
		for i = 1, 4 do
			if board.screws[i] then screwDone += 1 end
		end
	end
	local boardCfg = board and Boards.List[board.boardId]
	local needsFlash = (board ~= nil and not board.repairOrderId and not board.isDonor and board.tested == true and board.quality ~= "Poor" and boardCfg ~= nil and boardCfg.NeedsFlash == true and not board.flashed)
	local canOptFlash = (board ~= nil and not board.repairOrderId and not board.isDonor and board.tested == true and board.quality ~= "Poor" and not board.caseInstalled and boardCfg ~= nil and boardCfg.OptionalFlash == true and not board.flashed)
	if ext.flashBtn then
		ext.flashBtn.Visible = needsFlash or canOptFlash
		ext.flashBtn.Text = if needsFlash then "Прошить USB-C" else "Калибровка USB-C"
	end
	if installCaseBtn then
		local needInstall = (board ~= nil and not board.repairOrderId and not board.isDonor and board.tested == true and board.quality ~= "Poor" and not needsFlash and not board.caseInstalled)
		installCaseBtn.Visible = needInstall
		if needInstall then
			installCaseBtn.Text = if trayHasCase then "Надеть корпус" else "Нет корпуса (ПК)"
			installCaseBtn.BackgroundColor3 = if trayHasCase then UIKit.Theme.Accent else UIKit.Theme.PanelAlt
			installCaseBtn.TextColor3 = if trayHasCase then UIKit.Theme.Text else UIKit.Theme.Amber
		end
	end
	if ext.thermalBtn then
		local hasThermal = state ~= nil and state.ownedEquipment ~= nil and state.ownedEquipment.ThermalCam == true
		ext.thermalBtn.Visible = hasThermal
		if not hasThermal and ext.Thermal.IsActive() then
			ext.Thermal.SetActive(false)
		end
		local tOn = ext.Thermal.IsActive()
		ext.thermalBtn.BackgroundColor3 = if tOn then UIKit.Theme.Primary else UIKit.Theme.PanelAlt
		ext.thermalBtn.TextColor3 = UIKit.Theme.Text
	end
	if scope.button then
		scope.button.Visible=board~=nil and not board.caseInstalled
		if not scope.button.Visible then
			if scope.active then StationMotion.ResetScope() end
			scope.focus=nil
			scope.active=false
			scope.button.Text="Лупа [M]"
		end
	end
	if packBoardBtn then
		local canPack = (board ~= nil and board.tested == true and board.quality ~= "Poor" and board.cased == true)
		packBoardBtn.Visible = canPack and not board.repairOrderId
		packBoardBtn.BackgroundColor3 = if canPack then UIKit.Theme.GreenDark else UIKit.Theme.PanelAlt
	end
	if discardBtn then
		discardBtn.Visible = board~=nil and not board.repairOrderId
	end
	if deliverBtn then
		local ready = board ~= nil and order ~= nil and board.boardId == order.boardId and board.tested == true and board.quality ~= "Poor" and (board.repairOrderId ~= nil or board.cased == true)
		if order and (order.quantity or 1)>1 then
			local count=if ready then 1 else 0
			for _,d in state.finishedDevices or {} do if d.boardId==order.boardId and d.quality~="Poor" then count+=1 end end
			ready=count>=order.quantity
		end
		deliverBtn.Visible = ready
		deliverBtn.BackgroundColor3 = UIKit.Theme.GreenDark
	end
	if rotateBtn then
		rotateBtn.Visible = (toolMode == "Hands" and heldPartUid ~= nil and not (heldItemId and PCB_TO_BOARD_ID[heldItemId]) and not isCaseItem(heldItemId))
		rotateBtn.Text = string.format("Повернуть [R] (%d°)", heldYaw)
	end
	if ext.contextStrip then
		local anyCtx = (toolMode == "Meter")
			or (rotateBtn ~= nil and rotateBtn.Visible)
			or (testPowerBtn ~= nil and testPowerBtn.Visible)
			or (ext.flashBtn ~= nil and ext.flashBtn.Visible)
			or (installCaseBtn ~= nil and installCaseBtn.Visible)
			or (packBoardBtn ~= nil and packBoardBtn.Visible)
			or (deliverBtn ~= nil and deliverBtn.Visible)
			or (discardBtn ~= nil and discardBtn.Visible)
		ext.contextStrip.Visible = anyCtx
	end
	if partActionStrip then
		partActionStrip.Position = UDim2.new(0.5, 0, 1, if ext.contextStrip and ext.contextStrip.Visible then -150 else -112)
	end
	do
		local eqId = (state and state.equippedTool) or "CheapIron"
		local toolCfg = Tools.List[eqId] or Tools.List.CheapIron
		local curTemp = if toolCfg.CanAdjustTemp
			then math.clamp(math.round((tonumber(state and state.stationTempC) or toolCfg.DefaultTempC) / 5) * 5, toolCfg.MinTempC, toolCfg.MaxTempC)
			else toolCfg.DefaultTempC
		ext.HUD.UpdateStationPanel(eqId, toolCfg, curTemp, true)
	end

	local placedCount, totalS = 0, 0
	local cleanCount, totalP = 0, 0
	if board then
		totalS = #(board.sockets or {})
		for _, s in ipairs(board.sockets or {}) do
			if s.placedPart then placedCount += 1 end
		end
		totalP = #(board.pads or {})
		for _, p in ipairs(board.pads or {}) do
			if p.state == "Clean" then cleanCount += 1 end
		end
	end

	-- Auto-zoom onto blue mat once all parts are placed; reset zoom only after board leaves mat
	if not board then
		if hadActiveBoard then
			hadActiveBoard = false
			autoZoomTriggered = false
			zoomTarget = 0
		end
	else
		hadActiveBoard = true
		if totalS > 0 and placedCount == totalS and not autoZoomTriggered then
			autoZoomTriggered = true
			zoomTarget = preferredSolderZoom
			if pushToast then
				pushToast("Все детали на плате — комфортное приближение! (Колёсико запоминает ваш зум)", UIKit.Theme.Cyan)
			end
		elseif placedCount < totalS then
			autoZoomTriggered = false
		end
	end

	if boardTelemetryLabel then
		if not board then
			if trayHasPCB then
				boardTelemetryLabel.Text = "Плата ждёт в лотке. Положите её на коврик."
				boardTelemetryLabel.TextColor3 = UIKit.Theme.Cyan
			else
				boardTelemetryLabel.Text = "В лотке нет платы. Купите PCB для сборки."
				boardTelemetryLabel.TextColor3 = UIKit.Theme.Amber
			end
		elseif board and board.isDonor then
			boardTelemetryLabel.Text = "ДОНОР: выпаивайте годные детали оплёткой [5] -> забирайте в лоток [1]"
			boardTelemetryLabel.TextColor3 = UIKit.Theme.Amber
		elseif board.tested and board.testSummary then
			local _, _, oscHdr = computeOscilloscopeSignal(state)
			local oscBadge = oscHdr:gsub("^CH1%s+", "")
			if board.quality == "Poor" then
				boardTelemetryLabel.Text = "Провал: " .. board.testSummary .. " · Осц: " .. oscBadge
				boardTelemetryLabel.TextColor3 = UIKit.Theme.Red
			elseif needsFlash then
				boardTelemetryLabel.Text = "ЛБП OK (" .. board.testSummary .. ") → Нужна прошивка USB-C!"
				boardTelemetryLabel.TextColor3 = UIKit.Theme.Cyan
			elseif not board.repairOrderId and not board.caseInstalled then
				boardTelemetryLabel.Text = "ЛБП OK (" .. board.testSummary .. ") → Наденьте корпус!"
				boardTelemetryLabel.TextColor3 = UIKit.Theme.Cyan
			elseif not board.repairOrderId and not board.cased then
				boardTelemetryLabel.Text = string.format("Корпус надет · Винты [6]: %d/4", screwDone)
				boardTelemetryLabel.TextColor3 = UIKit.Theme.Amber
			elseif hasOrder then
				boardTelemetryLabel.Text = "ГОТОВО (" .. board.testSummary .. " · Осц: " .. oscBadge .. ") → Сдайте или упакуйте!"
				boardTelemetryLabel.TextColor3 = UIKit.Theme.Green
			else
				boardTelemetryLabel.Text = "ГОТОВО (" .. board.testSummary .. " · Осц: " .. oscBadge .. ") → Упакуйте на склад!"
				boardTelemetryLabel.TextColor3 = UIKit.Theme.Green
			end
		elseif lastTestResult and not lastTestResult.ok and lastTestResult.message then
			boardTelemetryLabel.Text = lastTestResult.message
			boardTelemetryLabel.TextColor3 = UIKit.Theme.Amber
		else
			boardTelemetryLabel.Text = string.format("Плата: %d/%d деталей • %d/%d чистых паек", placedCount, totalS, cleanCount, totalP)
			boardTelemetryLabel.TextColor3 = UIKit.Theme.Text
		end
	end

	if hintLabel then
		local hintsOn = ext.Settings.Get("showHints") ~= false
		hintLabel.Visible = hintsOn and not (state and state.firstOrder == "active")
		if board and board.isDonor then
			hintLabel.Text = "Донорская плата: оплётка [5] снимает припой (-$3), затем руки [1] забирают деталь на лоток"
		elseif needsFlash then
			hintLabel.Text = "Контроллер готов к прошивке — нажмите «Прошить USB-C» в доке перед сборкой корпуса"
		elseif toolMode=="Meter" then
			if boardTelemetryLabel then
				boardTelemetryLabel.Text=lastMeasurement and ("Последний замер   "..lastMeasurement) or ("Мультиметр   "..METER_LABELS[meterMode].."   ·   Щупы свободны")
				boardTelemetryLabel.TextColor3=if lastMeasurement then meterColor else UIKit.Theme.Text
			end
			hintLabel.Text="Нажмите на деталь для замера или на контакт для проверки пайки. Смена режима — Q/E."
		elseif not board then
			if heldPartUid and heldItemId and PCB_TO_BOARD_ID[heldItemId] then
				hintLabel.Text = "Отлично! Кликните по синему коврику в центре верстака чтобы уложить плату PCB"
			else
				hintLabel.Text = "Кликните по плате PCB в лотке инструментом [1 Руки] • Или проверьте детали [2 Мульт.] перед установкой"
			end
		elseif toolMode == "Hands" then
			if heldPartUid and isCaseItem(heldItemId) then
				hintLabel.Text = "Кликните по подсвеченной зоне платы чтобы установить корпус (после успешного [7 Тест ЛБП])"
			elseif heldPartUid then
				hintLabel.Text = string.format("Держите деталь (угол %d°) • [R] поворот полярности по меткам на плате • Клик по синему слоту • [ПКМ] отмена", heldYaw)
			elseif placedCount < totalS then
				hintLabel.Text = "Шаг 2 [1 Руки]: кликните по детали в лотке слева и вставьте её в соответствующий слот на плате"
			elseif board.tested and board.quality ~= "Poor" then
				if not board.repairOrderId and not board.caseInstalled then
					hintLabel.Text = "Возьмите корпус в лотке (или нажмите «Надеть корпус» в доке). Закажите корпус в магазине ПК, если лоток пуст."
				elseif not board.repairOrderId and not board.cased then
					hintLabel.Text = "Выберите [6 Отвёртка] и кликните по всем 4 угловым винтам корпуса"
				else
					hintLabel.Text = "Устройство в корпусе готово! Нажмите «Упаковать на склад» или «Сдать заказ»"
				end
			elseif cleanCount < totalP then
				hintLabel.Text = "Все детали стоят! Выберите [3 Флюс] и [4 Паяльник] для пайки золотых площадок"
			else
				hintLabel.Text = "Все контакты пропаяны! Нажмите [7 Тест ЛБП] для проверки питания платы"
			end

		elseif toolMode == "Flux" then
			hintLabel.Text = "Шаг 3 [3 Флюс]: кликните по золотым площадкам контактов — флюс расширяет зелёное окно пайки"
		elseif toolMode == "Iron" then
			local eqId = (state and state.equippedTool) or "CheapIron"
			local toolCfg = Tools.List[eqId] or Tools.List.CheapIron
			local tMin, tMax, _, sp = Tools.GetHeatWindow(eqId, false, state and state.stationTempC)
			hintLabel.Text = string.format("Шаг 4 (%s · %d°C): держите ЛКМ до расплава (%.2f–%.2fс) • Потом [7 Тест ЛБП]", toolCfg.Name, sp, tMin, tMax)
		elseif toolMode == "Braid" then
			hintLabel.Text = "Оплётка [5]: чистит нагар/перемычку (-$3) или восстанавливает оторванный пятак перемычкой (-$4)"
		elseif toolMode == "Screwdriver" then
			hintLabel.Text = string.format("Отвёртка [6]: кликайте по угловым винтам корпуса для сборки (%d/4)", screwDone)
		end
	end
	if journal and journalRows and journalToggle then
		local repair = board and board.repairOrderId ~= nil
		journalToggle.Visible = repair == true
		journal.Visible = repair == true and (if journalOpen==nil then overlayRoot.AbsoluteSize.X>=1080 else journalOpen)
		journalToggle.Text = if journal.Visible then "Скрыть замеры" else "Журнал замеров"
		if repair then
			local rows = {}
			for _,socket in board.sockets do
				local part=socket.placedPart
				local status, color="Без замера","#A4B4C5"
				if not part then status="Снята"
				elseif part.inspected then
					local good=part.defect=="None"
					status=(if good then "Норма" else "Брак").."  ·  "..tostring(part.readout)
					color=if good then "#98D9B7" else "#FF998C"
				end
				table.insert(rows,"<b>"..(socket.label or socket.id).."</b>\n<font color='"..color.."'>"..status.."</font>")
			end
			journalRows.Text=table.concat(rows,"\n\n")
		end
	end
	if board and board.repairOrderId and not state.repairLessonDone and boardTelemetryLabel and hintLabel then
		local title, action=RepairBenchGuide.step(board,state.inventory or {},heldPartUid)
		boardTelemetryLabel.Text=title
		hintLabel.Text=action
		if toolMode=="Meter" and lastMeasurement then
			boardTelemetryLabel.Text=lastMeasurement
			boardTelemetryLabel.TextColor3=meterColor
		end
	end
	if isOpen and state and (state.firstOrder == "active" or (not state.repairLessonDone and state.activeOrder and state.activeOrder.kind=="Repair")) and Workbench3D.OnGuideInput then
		Workbench3D.OnGuideInput()
	elseif ext.guidePart or (ext.guideStroke and ext.guideStroke.Parent) then
		Workbench3D.GetFirstCue(nil,false)
	end
end

-- Intersect the ray with each pad's own face. The slightly expanded screen-space
-- margin follows zoom cleanly; overlapping margins resolve to the nearest centre.
local function pickPad(ray: Ray, cam: Camera, touch: boolean): BasePart?
	local best, bestDistance = nil, math.huge
	local pixelAngle = 2 * math.tan(math.rad(cam.FieldOfView) / 2) / math.max(cam.ViewportSize.Y, 1)
	for _, pad in padClickParts do
		local normal = pad.CFrame.UpVector
		local incidence = ray.Direction:Dot(normal)
		if incidence >= -0.001 then continue end
		local distance = (pad.Position - ray.Origin):Dot(normal) / incidence
		if distance <= 0 then continue end
		local offset = ray.Origin + ray.Direction * distance - pad.Position
		local margin = math.min(if touch then 0.075 else 0.034, distance * pixelAngle * (if touch then 11 else 6))
		if offset.Magnitude <= pad.Size.X * 0.5 + margin and offset.Magnitude < bestDistance then
			best, bestDistance = pad, offset.Magnitude
		end
	end
	return best
end

-- UserInputService:GetMouseLocation() uses Viewport coords (with TopBar inset),
-- whereas InputObject.Position uses Screen coords (without TopBar inset).
local function pointerRay(cam: Camera, screenPoint: Vector2?): Ray
	if screenPoint then
		return cam:ScreenPointToRay(screenPoint.X, screenPoint.Y)
	end
	if pointerTouch then
		return cam:ScreenPointToRay(pointerTouch.Position.X, pointerTouch.Position.Y)
	end
	local loc = UserInputService:GetMouseLocation()
	return cam:ViewportPointToRay(loc.X, loc.Y)
end

local function raycastTarget(screenPoint: Vector2?): (any?, string?, Instance?)
	local cam = Workspace.CurrentCamera
	if not cam then
		return nil, nil, nil
	end
	local unitRay = pointerRay(cam, screenPoint)
	local st = getState and getState() or nil
	local placement=mat.mode or (not (st and st.activeBoard) and heldItemId and PCB_TO_BOARD_ID[heldItemId])
	if placement then
		local cf,x,z=mat.hit(unitRay,placement)
		if cf then return {Position=cf.Position,MatX=x,MatZ=z},"MatDrop",Station.ServiceMat.WorkFace end
		if mat.mode then return nil,nil,nil end
	end
	local casedOpen = st and st.activeBoard and st.activeBoard.caseInstalled == true


	if not casedOpen and (toolMode=="Meter" or toolMode=="Flux" or toolMode=="Iron" or toolMode=="Braid") then
		local pad=pickPad(unitRay,cam,pointerTouch~=nil)
		if pad then return {Position=pad.Position,Instance=pad},"Pad",pad end
	end

	-- Include only interactive targets relevant to the active toolMode + DragPlane
	local filter: { Instance } = {}
	if DragPlane then
		table.insert(filter, DragPlane)
	end
	if toolMode == "Screwdriver" then
		for _, p in ipairs(screwClickParts) do
			table.insert(filter, p)
		end
	elseif toolMode == "Hands" then
		for _, p in ipairs(trayClickParts) do
			table.insert(filter, p)
		end
		if heldPartUid and isCaseItem(heldItemId) and caseDropPart then
			table.insert(filter, caseDropPart)
		elseif not casedOpen then
			for _, p in ipairs(installedSocketParts) do
				table.insert(filter, p)
			end
		end
		if casedOpen then
			for _, p in ipairs(screwClickParts) do
				table.insert(filter, p)
			end
		end

	elseif toolMode == "Meter" and not casedOpen then
		for _,p in ipairs(installedSocketParts) do table.insert(filter,p) end
		for _, p in ipairs(trayClickParts) do
			table.insert(filter, p)
		end
	elseif toolMode == "Meter" then
		for _, p in ipairs(trayClickParts) do
			table.insert(filter, p)
		end
	end

	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = filter
	local res = Workspace:Raycast(unitRay.Origin, unitRay.Direction * 40, params)
	if res and res.Instance then
		local inst = res.Instance
		if inst:GetAttribute("TrayPartUid") then
			return res, "Tray", inst
		elseif inst:GetAttribute("ScrewIndex") then
			return res, "Screw", inst
		elseif inst:GetAttribute("CaseDrop") then
			return res, "CaseDrop", inst
		elseif inst:GetAttribute("SocketId") then
			return res, "Socket", inst
		elseif inst:GetAttribute("MatDrop") then
			return res, "MatDrop", inst
		end
	end

	if toolMode == "Hands" and not casedOpen then
		local pad = pickPad(unitRay, cam, pointerTouch ~= nil)
		if pad then
			return { Position = pad.Position, Instance = pad }, "Pad", pad
		end
	end

	if not res or not res.Instance then
		return nil, nil, nil
	end
	return res, "Plane", res.Instance
end

local function stylePadTag(hit: BasePart, hovered: boolean, col: Color3?)
	local entry = padTagByHit[hit]
	if not entry then
		return
	end
	local tl = entry.label
	local stroke = entry.stroke
	if hovered then
		tl.Size = UDim2.fromOffset(54, 18)
		tl.TextSize = 11
		tl.BackgroundTransparency = 0.06
		tl.ZIndex = 5
		stroke.Transparency = 0.06
		if col then
			stroke.Color = col
		end
	else
		tl.Size = UDim2.fromOffset(40, 14)
		tl.TextSize = 9
		tl.BackgroundTransparency = 0.28
		tl.ZIndex = 1
		stroke.Transparency = 0.72
		stroke.Color = Color3.fromRGB(90, 100, 120)
	end
end

local function setHoveredPadTag(hit: BasePart?, col: Color3?)
	if hoveredPadTag == hit and hoveredPadTagCol == col then
		return
	end
	if hoveredPadTag and hoveredPadTag ~= hit and hoveredPadTag.Parent then
		stylePadTag(hoveredPadTag, false, nil)
	end
	hoveredPadTag = hit
	hoveredPadTagCol = col
	if hit and hit.Parent then
		stylePadTag(hit, true, col)
	end
end

local function updateHoverTooltip(targetKind: string?, inst: Instance?, state: { [string]: any }?)
	if not tooltipFrame or not tooltipTitle or not tooltipSub or not hoverHighlight then
		return
	end
	hoverHighlight.Adornee = nil
	if padHoverRing then
		padHoverRing.Transparency = 1
	end
	if solderingPadId ~= nil then
		setHoveredPadTag(nil, nil)
		tooltipFrame.Visible = false
		return
	end

	local narrowTip = overlayRoot and overlayRoot.AbsoluteSize.X < 860
	local ctxOn = ext.contextStrip ~= nil and ext.contextStrip.Visible
	local partOn = partActionStrip ~= nil and partActionStrip.Visible
	local tipYOffset = if partOn and ctxOn then -192 elseif partOn or ctxOn then -152 else -112
	if narrowTip then tipYOffset -= 16 end
	tooltipFrame.Position = UDim2.new(0.5, 0, 1, tipYOffset)

	if targetKind == "Tray" and inst then
		setHoveredPadTag(nil, nil)
		local uid = inst:GetAttribute("TrayPartUid")
		local part = findPartInState(state, uid)
		if part then
			local cfg = Components.List[part.itemId] or {}
			tooltipTitle.Text = if part.isRock then "КАМЕНЬ (подмена!)" else (cfg.Name or part.itemId)
			if not part.inspected then
				tooltipSub.Text = string.format("Источник: %s • Не проверено [нужен %s]", part.source or "?", cfg.ExpectedMode or "V")
				tooltipSub.TextColor3 = UIKit.Theme.Muted
			else
				tooltipSub.Text = string.format("Показание: %s • Дефект: %s", tostring(part.readout), tostring(part.defect))
				tooltipSub.TextColor3 = if part.defect == "None" then UIKit.Theme.Green else UIKit.Theme.Red
			end
			if tooltipStroke then tooltipStroke.Color = UIKit.Theme.Accent end
			if tooltipAccentBar then tooltipAccentBar.BackgroundColor3 = UIKit.Theme.Accent end
			if inst.Parent and inst.Parent:IsA("Model") then
				hoverHighlight.Adornee = inst.Parent
				hoverHighlight.OutlineColor = Color3.fromRGB(96, 165, 250)
			end
			tooltipFrame.Visible = true
			return
		end
	elseif targetKind == "Socket" and inst then
		setHoveredPadTag(nil, nil)
		local sid = inst:GetAttribute("SocketId")
		local expId = inst:GetAttribute("ExpectedComponentId")
		local cfg = Components.List[expId] or {}
		local hasPart = inst:GetAttribute("HasPlacedPart") == true
		local socketLabel=tostring(sid)
		for _,socket in (state and state.activeBoard and state.activeBoard.sockets or {}) do
			if socket.id==sid then socketLabel=socket.label or socketLabel break end
		end
		tooltipTitle.Text = socketLabel
		tooltipSub.Text = if hasPart then "Установлена: " .. (cfg.ShortName or tostring(expId)) else "Ожидает: " .. (cfg.ShortName or tostring(expId))
		tooltipSub.TextColor3 = UIKit.Theme.Cyan
		if toolMode=="Meter" and hasPart then tooltipSub.Text=if autoMeter then "Нажмите для замера · режим выбирается автоматически" else (cfg.ShortName or sid).." · выберите "..(METER_LABELS[cfg.ExpectedMode] or "♪") end
		local col = if heldPartUid and heldItemId == expId then UIKit.Theme.Green else UIKit.Theme.Cyan
		if tooltipStroke then tooltipStroke.Color = col end
		if tooltipAccentBar then tooltipAccentBar.BackgroundColor3 = col end
		local placedModel = if hasPart and inst.Parent then inst.Parent:FindFirstChild("Placed_" .. tostring(sid)) else nil
		hoverHighlight.Adornee = placedModel or inst
		hoverHighlight.OutlineColor = col
		tooltipFrame.Visible = true
		return
	elseif targetKind == "CaseDrop" and inst then
		setHoveredPadTag(nil, nil)
		tooltipTitle.Text = "Установка корпуса"
		tooltipSub.Text = "ЛКМ — надеть корпус на проверенную плату"
		tooltipSub.TextColor3 = UIKit.Theme.Green
		if tooltipStroke then tooltipStroke.Color = UIKit.Theme.Green end
		if tooltipAccentBar then tooltipAccentBar.BackgroundColor3 = UIKit.Theme.Green end
		hoverHighlight.Adornee = inst
		hoverHighlight.OutlineColor = UIKit.Theme.Green
		tooltipFrame.Visible = true
		return
	elseif targetKind == "Screw" and inst then
		setHoveredPadTag(nil, nil)
		local idx = tonumber(inst:GetAttribute("ScrewIndex")) or 1
		local tight = inst:GetAttribute("Tightened") == true
		tooltipTitle.Text = string.format("Угловой винт #%d", idx)
		tooltipSub.Text = if tight
			then "Затянут до упора"
			elseif toolMode == "Screwdriver" then "ЛКМ — затянуть винт отвёрткой"
			else "Выберите [6 Отвёртка] чтобы затянуть винт"
		local col = if tight then normalColor elseif toolMode == "Screwdriver" then UIKit.Theme.Amber else UIKit.Theme.Cyan
		tooltipSub.TextColor3 = col
		if tooltipStroke then tooltipStroke.Color = col end
		if tooltipAccentBar then tooltipAccentBar.BackgroundColor3 = col end
		local screwMod = inst.Parent and inst.Parent:FindFirstChild("Screw_" .. tostring(idx))
		hoverHighlight.Adornee = screwMod or inst
		hoverHighlight.OutlineColor = col
		tooltipFrame.Visible = true
		return
	elseif targetKind == "MatDrop" and inst then
		setHoveredPadTag(nil, nil)
		if mat.mode then tooltipFrame.Visible=false;return end
		tooltipTitle.Text = "Место для платы PCB"
		if heldPartUid and heldItemId and PCB_TO_BOARD_ID[heldItemId] then
			tooltipSub.Text = "Нажмите ЛКМ чтобы уложить плату на коврик!"
			tooltipSub.TextColor3 = UIKit.Theme.Green
			hoverHighlight.OutlineColor = UIKit.Theme.Green
			if tooltipStroke then tooltipStroke.Color = UIKit.Theme.Green end
			if tooltipAccentBar then tooltipAccentBar.BackgroundColor3 = UIKit.Theme.Green end
		else
			tooltipSub.Text = "Возьмите плату PCB из левого лотка"
			tooltipSub.TextColor3 = UIKit.Theme.Cyan
			hoverHighlight.OutlineColor = UIKit.Theme.Cyan
			if tooltipStroke then tooltipStroke.Color = UIKit.Theme.Cyan end
			if tooltipAccentBar then tooltipAccentBar.BackgroundColor3 = UIKit.Theme.Cyan end
		end
		hoverHighlight.Adornee = inst
		tooltipFrame.Visible = true
		return
	elseif targetKind == "Pad" and inst then
		local pLabel = tostring(inst:GetAttribute("PadLabel") or "")
		local pState = tostring(inst:GetAttribute("PadState") or "Empty")
		local ownerName = tostring(inst:GetAttribute("OwnerName") or "")
		local measuredState = tostring(inst:GetAttribute("MeasuredState") or "")
		local isRepair = inst:GetAttribute("IsRepair") == true
		local hasFlux = inst:GetAttribute("HasFlux") == true
		local hiddenState = isRepair
			and measuredState == ""
			and pState ~= "Empty"
			and pState ~= "Bridged"
			and pState ~= "Burnt"
			and pState ~= "Lifted"

		local joints = {
			Clean = "Пайка исправна",
			Cold = "Холодная пайка",
			Bridged = "Перемычка из припоя",
			Burnt = "Повреждённая дорожка",
			Lifted = "Оторван пятак (обрыв дорожки)",
			Empty = "Без припоя",
		}
		local stateText = if hiddenState then "Не проверено щупом" else (joints[pState] or "Проверить пайку")
		local cleanOwner = (ownerName:gsub("%s*%b()", "")):gsub("^%s+", ""):gsub("%s+$", "")
		local ownerSuffix = if cleanOwner ~= "" then " (" .. cleanOwner .. ")" else ""
		tooltipTitle.Text = "Контакт " .. pLabel .. ownerSuffix .. "  ·  " .. stateText

		local tMin, tMax, _, sp = Tools.GetHeatWindow(state and state.equippedTool, hasFlux, state and state.stationTempC)
		local meltHi = math.min(295, sp - 15)

		local action = ""
		if toolMode == "Hands" then
			action = if heldPartUid
				then "Отпустите деталь ПКМ или нажмите [2–5] для инструмента"
				else "Нажмите [2] Мульт., [3] Флюс, [4] Паяльник или [5] Оплётка"
		elseif toolMode == "Meter" then
			action = if autoMeter or meterMode == "Beep"
				then "ЛКМ — прозвонить пайку контакта (♪)"
				else "ЛКМ — замерить контакт (" .. (METER_LABELS[meterMode] or meterMode) .. ")"
		elseif toolMode == "Flux" then
			if pState == "Empty" or pState == "Cold" then
				action = if hasFlux
					then "Флюс уже нанесён — нажмите [4] Паяльник для пайки"
					else "ЛКМ — нанести флюс (+к окну нагрева паяльника)"
			elseif pState == "Lifted" then
				action = "Пятак оторван — сначала восстановите дорожку перемычкой [5]"
			elseif pState == "Bridged" then
				action = "При перемычке флюс не нужен — снимите [5] Оплёткой"
			elseif pState == "Burnt" then
				action = "Дорожка повреждена — зачистите [5] Оплёткой"
			else
				action = "Пайка уже исправна"
			end
		elseif toolMode == "Iron" then
			if pState == "Clean" then
				action = "Пайка исправна — перегрев повредит дорожку!"
			elseif pState == "Lifted" then
				action = "Пятак оторван — паять некуда! Восстановите [5] Оплёткой (-$4)"
			elseif pState == "Bridged" then
				action = "Перемычка — сначала уберите лишний припой [5] Оплёткой"
			else
				action = string.format(
					"Удерживайте ЛКМ до расплава (215–%d°C · %.2f–%.2fс)%s",
					meltHi,
					tMin,
					tMax,
					if hasFlux then " · Флюс" else " · [3] Флюс"
				)
			end
		else -- Braid
			if pState == "Lifted" then
				action = "ЛКМ — восстановить оторванную дорожку медной перемычкой (-$4)"
			elseif pState == "Bridged" then
				action = "ЛКМ — снять лишний припой (убрать перемычку)"
			elseif pState == "Burnt" then
				action = "ЛКМ — зачистить повреждённую дорожку для повторной пайки"
			elseif pState == "Cold" or pState == "Clean" then
				action = "ЛКМ — снять припой с контакта"
			else
				action = "Контакт пуст — снимать припой не нужно"
			end
		end

		tooltipSub.Text = action .. (if hasFlux and toolMode ~= "Flux" and toolMode ~= "Iron" then "  ·  Флюс нанесён" else "")
		local ringCol = if hiddenState
			then (if toolMode == "Meter" then UIKit.Theme.Cyan else modeColor)
			elseif pState == "Clean" then normalColor
			elseif pState == "Empty" then modeColor
			else faultColor
		tooltipSub.TextColor3 = ringCol
		if tooltipStroke then tooltipStroke.Color = ringCol end
		if tooltipAccentBar then tooltipAccentBar.BackgroundColor3 = ringCol end
		if padHoverRing then
			local ringDia = math.max(.156*scope.scale,(inst :: BasePart).Size.X+.032*scope.scale)
			padHoverRing.Size = Vector3.new(.004*scope.scale, ringDia, ringDia)
			padHoverRing.CFrame = (inst :: BasePart).CFrame * CFrame.new(0, -0.0055*scope.scale, 0) * CFrame.Angles(0, 0, math.rad(90))
			padHoverRing.Color = ringCol
			padHoverRing.Transparency = 0.14
		end
		setHoveredPadTag(inst :: BasePart, ringCol)
		tooltipFrame.Visible = true
		return
	end

	setHoveredPadTag(nil, nil)
	tooltipFrame.Visible = false
end

local function computeToolHandleDir(targetPos: Vector3): Vector3
	local cam = Workspace.CurrentCamera
	local camCF = if cam then cam.CFrame else CFrame.lookAt(Vector3.new(0, 6, -6), Vector3.new(0, 3.5, -10))
	local camRight = camCF.RightVector
	local camFwd = camCF.LookVector
	local anchorPos = getBoardAnchorCFrame().Position
	local relRight = (targetPos - anchorPos):Dot(camRight)
	local sideSign = if relRight < -0.15 then -1 else 1
	local dir = camRight * (0.85 * sideSign) + camFwd * 0.42 + Vector3.new(0, 0.92, 0)
	return dir.Unit
end

local function positionYUpToolAt(model: Model?, tipTarget: Vector3, handleLen: number)
	if not model then
		return
	end
	local stroke,action=StationMotion.Stroke()
	local yAxis = computeToolHandleDir(tipTarget)
	tipTarget-=yAxis*(.036*scope.scale*stroke)

	local refVec = if math.abs(yAxis.Z) < 0.9 then Vector3.new(0, 0, 1) else Vector3.new(1, 0, 0)
	local xAxis = yAxis:Cross(refVec).Unit
	local zAxis = xAxis:Cross(yAxis).Unit
	local pivotPos = tipTarget + yAxis * handleLen
	model:PivotTo(CFrame.fromMatrix(pivotPos, xAxis, yAxis, zAxis)*CFrame.Angles(0,if action=="TightenScrew" then math.pi*stroke else 0,0))
end

local function positionSolderIronAt(tipTarget: Vector3, depressed: boolean)
	if not cursorIronModel then
		return
	end
	setModelVisible(cursorIronModel, true)
	local isHotAir = (lastBuiltToolId == "HotAirStation")
	local lift = (if isHotAir then (if depressed then 0.06 else 0.18) else (if depressed then 0.015 else 0.14))*scope.scale
	local tipPos = tipTarget + Vector3.new(0, if depressed and not isHotAir then 0 else lift, 0)
	local xAxis = computeToolHandleDir(tipTarget)
	local zAxis = xAxis:Cross(Vector3.new(0, 1, 0))
	if zAxis.Magnitude < 1e-4 then
		zAxis = Vector3.new(0, 0, 1)
	else
		zAxis = zAxis.Unit
	end
	local yAxis = zAxis:Cross(xAxis).Unit
	local pivotPos = tipPos
	cursorIronModel:PivotTo(CFrame.fromMatrix(pivotPos, xAxis, yAxis, zAxis))
end

local function computeJointTempC(elapsed: number, tMin: number, tMax: number, burnDelta: number, setpointC: number): number
	local sp = math.max(260, setpointC)
	local wetTop = math.min(295, sp - 15)
	local overTop = math.min(335, sp - 5)
	local bd = math.max(0.25, burnDelta)
	if elapsed <= 0 then
		return 28
	elseif elapsed <= tMin then
		local a = math.clamp(elapsed / math.max(0.05, tMin), 0, 1)
		return 28 + (215 - 28) * (a ^ 0.85)
	elseif elapsed <= tMax then
		local a = math.clamp((elapsed - tMin) / math.max(0.05, tMax - tMin), 0, 1)
		return 215 + (wetTop - 215) * a
	elseif elapsed <= tMax + bd then
		local a = math.clamp((elapsed - tMax) / bd, 0, 1)
		return wetTop + (overTop - wetTop) * a
	else
		local extra = elapsed - (tMax + bd)
		return math.min(sp, overTop + math.max(0, sp - overTop) * (1 - math.exp(-extra * 2.2)))
	end
end

local function destroyHeatGui()
	if solderHeatGui then
		solderHeatGui:Destroy()
		solderHeatGui = nil
		solderHeatStroke = nil
		solderHeatRule = nil
		solderHeatTempLabel = nil
		solderHeatPhaseLabel = nil
		solderHeatTimeLabel = nil
		solderHeatFill = nil
		solderHeatNeedle = nil
	end
	if solderLiveMelt then
		solderLiveMelt:Destroy()
		solderLiveMelt = nil
	end
	if solderLiveHalo then
		solderLiveHalo:Destroy()
		solderLiveHalo = nil
	end
end

local function stopSoldering(cancelOnly: boolean)
	if not solderingPadId then
		return
	end
	local padId = solderingPadId
	solderingPadId = nil
	solderingPadPart = nil
	GarageAudio.SetSoldering(nil)
	destroyHeatGui()
	local st = getState and getState() or nil
	syncStationDeskVisual(st and st.equippedTool, st and st.stationTempC)

	if cursorIronSmoke then
		cursorIronSmoke.Rate = 24
		cursorIronSmoke.Enabled = false
	end
	if cursorIronTip then
		cursorIronTip.Material = Enum.Material.Metal
		cursorIronTip.Color = Color3.fromRGB(210, 175, 135)
	end

	if not cancelOnly then
		invoke("FinishSolderPad", { padId = padId })
	end
end

local function createHeatGui(targetPart: BasePart, tMin: number, tMax: number, burnDelta: number?, setpointC: number?)
	destroyHeatGui()
	if not overlayRoot then
		return
	end

	solderTMin = tMin
	solderTMax = tMax
	solderBurnDelta = burnDelta or 0.55
	solderSetpointC = setpointC or 350
	solderMaxScale = math.max(2.2, tMax + solderBurnDelta + 0.35)

	local hud = Instance.new("Frame")
	hud.Name = "SolderThermalHUD"
	local compact=Instance.new("UIScale",hud);compact.Scale=.90
	hud.Size = UDim2.fromOffset(196, 62)
	hud.AnchorPoint = Vector2.new(0.5, 1)
	hud.BackgroundColor3 = UIKit.Theme.Bg
	hud.BackgroundTransparency = 0
	hud.BorderSizePixel = 0
	hud.Active = false
	hud.ZIndex = 12
	hud.Parent = overlayRoot
	UIKit.AddCorner(hud, 3)

	local cam = Workspace.CurrentCamera
	if cam then
		local padSp = cam:WorldToScreenPoint(targetPart.Position)
		local hudW = math.max(240, overlayRoot.AbsoluteSize.X)
		local hudH = math.max(240, overlayRoot.AbsoluteSize.Y)
		local x = math.clamp(padSp.X, 112, math.max(112, hudW - 112))
		local y = math.clamp(padSp.Y - 38, 118, math.max(118, hudH - 156))
		hud.Position = UDim2.fromOffset(math.floor(x + 0.5), math.floor(y + 0.5))
	end

	solderHeatStroke = UIKit.AddStroke(hud, Color3.fromRGB(56, 74, 94), 1, 0)

	local topRule = Instance.new("Frame")
	topRule.Name = "TopRule"
	topRule.Size = UDim2.new(1, 0, 0, 2)
	topRule.BackgroundColor3 = Color3.fromRGB(108, 156, 194)
	topRule.BorderSizePixel = 0
	topRule.ZIndex = 14
	topRule.Parent = hud
	solderHeatRule = topRule

	local pointerStem = Instance.new("Frame")
	pointerStem.Name = "PointerStem"
	pointerStem.Size = UDim2.fromOffset(2, 6)
	pointerStem.AnchorPoint = Vector2.new(0.5, 0)
	pointerStem.Position = UDim2.new(0.5, 0, 1, 1)
	pointerStem.BackgroundColor3 = Color3.fromRGB(72, 90, 110)
	pointerStem.BorderSizePixel = 0
	pointerStem.ZIndex = 12
	pointerStem.Parent = hud

	local inner = Instance.new("Frame")
	inner.Name = "Inner"
	inner.Size = UDim2.new(1, -16, 1, -10)
	inner.Position = UDim2.fromOffset(8, 5)
	inner.BackgroundTransparency = 1
	inner.ZIndex = 13
	inner.Parent = hud

	local padLabel = tostring(targetPart:GetAttribute("PadLabel") or "PAD")
	local hasFlux = targetPart:GetAttribute("HasFlux") == true
	local headerLbl = Instance.new("TextLabel")
	headerLbl.Name = "PadHeader"
	headerLbl.Size = UDim2.new(1, -60, 0, 16)
	headerLbl.Position = UDim2.fromOffset(0, 0)
	headerLbl.BackgroundTransparency = 1
	headerLbl.RichText = true
	headerLbl.Font = UIKit.FontMono
	headerLbl.TextSize = 10
	headerLbl.TextColor3 = Color3.fromRGB(168, 184, 202)
	headerLbl.TextXAlignment = Enum.TextXAlignment.Left
	headerLbl.Text = if hasFlux then (padLabel .. ' <font color="#EAB308">· ФЛЮС</font>') else padLabel
	headerLbl.ZIndex = 14
	headerLbl.Parent = inner

	local tempLbl = Instance.new("TextLabel")
	tempLbl.Name = "TempReadout"
	tempLbl.Size = UDim2.fromOffset(58, 16)
	tempLbl.Position = UDim2.new(1, -58, 0, 0)
	tempLbl.BackgroundTransparency = 1
	tempLbl.Font = UIKit.FontMono
	tempLbl.TextSize = 14
	tempLbl.TextColor3 = Color3.fromRGB(226, 236, 245)
	tempLbl.TextXAlignment = Enum.TextXAlignment.Right
	tempLbl.Text = "28°C"
	tempLbl.ZIndex = 14
	tempLbl.Parent = inner
	solderHeatTempLabel = tempLbl

	local railWrap = Instance.new("Frame")
	railWrap.Name = "RailWrap"
	railWrap.Size = UDim2.new(1, 0, 0, 14)
	railWrap.Position = UDim2.fromOffset(0, 19)
	railWrap.BackgroundTransparency = 1
	railWrap.ZIndex = 14
	railWrap.Parent = inner

	local rail = Instance.new("Frame")
	rail.Name = "Rail"
	rail.Size = UDim2.new(1, 0, 0, 6)
	rail.AnchorPoint = Vector2.new(0, 0.5)
	rail.Position = UDim2.fromScale(0, 0.5)
	rail.BackgroundColor3 = Color3.fromRGB(20, 27, 36)
	rail.BorderSizePixel = 0
	rail.ClipsDescendants = true
	rail.ZIndex = 14
	rail.Parent = railWrap
	UIKit.AddCorner(rail, 1)

	for _, div in ipairs({ 0.25, 0.5, 0.75 }) do
		local ruler = Instance.new("Frame")
		ruler.Size = UDim2.fromOffset(1, 4)
		ruler.AnchorPoint = Vector2.new(0.5, 0.5)
		ruler.Position = UDim2.fromScale(div, 0.5)
		ruler.BackgroundColor3 = Color3.fromRGB(54, 68, 84)
		ruler.BorderSizePixel = 0
		ruler.ZIndex = 15
		ruler.Parent = rail
	end

	local sweetStart = math.clamp(tMin / solderMaxScale, 0.04, 0.90)
	local sweetEnd = math.clamp(tMax / solderMaxScale, sweetStart + 0.05, 0.95)
	local wetBand = Instance.new("Frame")
	wetBand.Name = "WettingBand"
	wetBand.Size = UDim2.fromScale(sweetEnd - sweetStart, 1)
	wetBand.Position = UDim2.fromScale(sweetStart, 0)
	wetBand.BackgroundColor3 = Color3.fromRGB(46, 152, 108)
	wetBand.BackgroundTransparency = 0.66
	wetBand.BorderSizePixel = 0
	wetBand.ZIndex = 15
	wetBand.Parent = rail

	local overBand = Instance.new("Frame")
	overBand.Name = "OverloadBand"
	overBand.Size = UDim2.fromScale(1 - sweetEnd, 1)
	overBand.Position = UDim2.fromScale(sweetEnd, 0)
	overBand.BackgroundColor3 = Color3.fromRGB(168, 48, 48)
	overBand.BackgroundTransparency = 0.74
	overBand.BorderSizePixel = 0
	overBand.ZIndex = 15
	overBand.Parent = rail

	for _, gateX in ipairs({ sweetStart, sweetEnd }) do
		local caliper = Instance.new("Frame")
		caliper.Name = "WettingCaliper"
		caliper.Size = UDim2.fromOffset(1, 12)
		caliper.AnchorPoint = Vector2.new(0.5, 0.5)
		caliper.Position = UDim2.fromScale(gateX, 0.5)
		caliper.BackgroundColor3 = Color3.fromRGB(116, 214, 166)
		caliper.BorderSizePixel = 0
		caliper.ZIndex = 17
		caliper.Parent = railWrap
	end

	local delamX = math.clamp((tMax + solderBurnDelta) / solderMaxScale, sweetEnd + 0.03, 0.99)
	local delamTick = Instance.new("Frame")
	delamTick.Name = "DelamTick"
	delamTick.Size = UDim2.fromOffset(1, 8)
	delamTick.AnchorPoint = Vector2.new(0.5, 0.5)
	delamTick.Position = UDim2.fromScale(delamX, 0.5)
	delamTick.BackgroundColor3 = Color3.fromRGB(220, 74, 74)
	delamTick.BackgroundTransparency = 0.25
	delamTick.BorderSizePixel = 0
	delamTick.ZIndex = 17
	delamTick.Parent = railWrap

	solderHeatFill = Instance.new("Frame")
	solderHeatFill.Name = "HeatTrace"
	solderHeatFill.Size = UDim2.new(0.01, 0, 0, 4)
	solderHeatFill.AnchorPoint = Vector2.new(0, 0.5)
	solderHeatFill.Position = UDim2.fromScale(0, 0.5)
	solderHeatFill.BackgroundColor3 = Color3.fromRGB(108, 156, 194)
	solderHeatFill.BorderSizePixel = 0
	solderHeatFill.ZIndex = 16
	solderHeatFill.Parent = rail

	local needle = Instance.new("Frame")
	needle.Name = "ReticleNeedle"
	needle.Size = UDim2.fromOffset(2, 14)
	needle.AnchorPoint = Vector2.new(0.5, 0.5)
	needle.Position = UDim2.fromScale(0, 0.5)
	needle.BackgroundColor3 = Color3.fromRGB(244, 248, 252)
	needle.BorderSizePixel = 0
	needle.ZIndex = 18
	needle.Parent = railWrap
	solderHeatNeedle = needle

	local phaseLbl = Instance.new("TextLabel")
	phaseLbl.Name = "PhaseLabel"
	phaseLbl.Size = UDim2.new(1, -44, 0, 14)
	phaseLbl.Position = UDim2.fromOffset(0, 37)
	phaseLbl.BackgroundTransparency = 1
	phaseLbl.Font = UIKit.FontMono
	phaseLbl.TextSize = 9
	phaseLbl.TextColor3 = Color3.fromRGB(162, 184, 206)
	phaseLbl.TextXAlignment = Enum.TextXAlignment.Left
	phaseLbl.Text = "ПРОГРЕВ ПЛОЩАДКИ"
	phaseLbl.ZIndex = 14
	phaseLbl.Parent = inner
	solderHeatPhaseLabel = phaseLbl

	local timeLbl = Instance.new("TextLabel")
	timeLbl.Name = "TimeLabel"
	timeLbl.Size = UDim2.fromOffset(42, 14)
	timeLbl.Position = UDim2.new(1, -42, 0, 37)
	timeLbl.BackgroundTransparency = 1
	timeLbl.Font = UIKit.FontMono
	timeLbl.TextSize = 9
	timeLbl.TextColor3 = Color3.fromRGB(122, 140, 160)
	timeLbl.TextXAlignment = Enum.TextXAlignment.Right
	timeLbl.Text = "0.00с"
	timeLbl.ZIndex = 14
	timeLbl.Parent = inner
	solderHeatTimeLabel = timeLbl

	solderHeatGui = hud

	if fxFolder then
		local melt = Instance.new("Part")
		melt.Name = "SolderLiveMelt"
		melt.Shape = Enum.PartType.Ball
		melt.Size = Vector3.new(0.036, 0.022, 0.036)*scope.scale
		melt.Material = Enum.Material.Slate
		melt.Color = Color3.fromRGB(138, 144, 152)
		melt.Reflectance = 0.05
		melt.Anchored = true
		melt.CanCollide = false
		melt.CanTouch = false
		melt.CastShadow = false
		melt.Position = targetPart.Position + Vector3.new(0, 0.004, 0)
		melt.Parent = fxFolder
		solderLiveMelt = melt

		local halo = Instance.new("Part")
		halo.Name = "SolderLiveHalo"
		halo.Shape = Enum.PartType.Cylinder
		halo.Size = Vector3.new(0.004, 0.156, 0.156)*scope.scale
		halo.Material = Enum.Material.Neon
		halo.Color = Color3.fromRGB(108, 152, 186)
		halo.Transparency = 0.78
		halo.Anchored = true
		halo.CanCollide = false
		halo.CanTouch = false
		halo.CastShadow = false
		halo.CFrame = targetPart.CFrame * CFrame.new(0, -0.0055*scope.scale, 0) * CFrame.Angles(0, 0, math.rad(90))
		halo.Parent = fxFolder
		solderLiveHalo = halo
	end
end

local function benchFieldOfView(camera, zoom)
	local vertical = 55 - 15 * zoom
	local aspect = camera.ViewportSize.X / math.max(1, camera.ViewportSize.Y)
	if aspect < 1.45 and aspect > 0 then
		vertical = math.deg(2 * math.atan(math.tan(math.rad(vertical) * 0.5) * 1.45 / aspect))
	end
	if camera.ViewportSize.Y < 441 then
		vertical = math.max(55, vertical)
	end
	return math.min(115, vertical)
end

local function updatePadTagPositions(cam: Camera)
	if not padTagsLayer or #padTagEntries == 0 then
		return
	end
	local stNow = getState and getState() or nil
	if stNow and stNow.activeBoard and stNow.activeBoard.caseInstalled == true then
		for _, entry in ipairs(padTagEntries) do
			if entry.label.Parent then
				entry.label.Visible = false
			end
		end
		return
	end
	local vpSize = cam.ViewportSize
	local baseLift = 11 + 8 * zoomAlpha
	for _, entry in ipairs(padTagEntries) do
		local hit = entry.hit
		local tl = entry.label
		if not hit.Parent or not tl.Parent then
			tl.Visible = false
			continue
		end
		local isHovered = (hit == hoveredPadTag)
		local sp, onScreen = cam:WorldToScreenPoint(hit.Position + Vector3.new(0, 0.015*scope.scale, 0))
		if onScreen and sp.Z > 0 and sp.X >= 0 and sp.X <= vpSize.X and sp.Y >= 0 and sp.Y <= vpSize.Y then
			local yLift = if isHovered then baseLift + 6 else baseLift
			tl.Position = UDim2.fromOffset(math.floor(sp.X + 0.5), math.floor(sp.Y - yLift + 0.5))
			tl.Visible = true
		else
			tl.Visible = false
		end
	end
end

local function onRenderStep(dt: number)
	if not isOpen then
		return
	end
	local cam = Workspace.CurrentCamera
	if cam then
		zoomAlpha += (zoomTarget - zoomAlpha) * math.clamp(dt * 7, 0, 1)
		local boardPosition=getBoardAnchorCFrame().Position
		local desiredFocus = CamFocusPart.Position:Lerp(boardPosition + Vector3.new(0, 0.03, 0.04), zoomAlpha)
		local origin=if scope.active then boardPosition else desiredFocus
		if not StationMotion.Entering() and not StationMotion.Scoping() and not solderingPadId then
			mat.step(dt,origin,if scope.active then scope.scale*scope.fov/11 else 1.65*(1-zoomAlpha*.75))
		end
		desiredFocus+=mat.pan
		if scope.active and not StationMotion.Scoping() then
			-- Map the pointer into board space independently of the moving camera.
			-- A stationary pointer must settle, not feed camera motion back into aim.
			local viewport=cam.ViewportSize
			local cursor=UserInputService:GetMouseLocation()
			if pointerTouch then
				local inset=game:GetService("GuiService"):GetGuiInset()
				cursor=Vector2.new(pointerTouch.Position.X,pointerTouch.Position.Y)+inset
			end
			if not scope.focus or not (pointerDown or solderingPadId or (scope.overTray and scope.overTray())) then
				local x=math.clamp((cursor.X/viewport.X-.5)*2.8,-1.25,1.25)
				local z=math.clamp((cursor.Y/viewport.Y-.5)*1.9,-.80,.80)
				scope.focus=boardPosition+mat.pan+Vector3.new(x,.075,z)*scope.scale
			end
			desiredFocus=scope.focus
		end
		cam.Focus = CFrame.new(desiredFocus)
		if StationMotion.Scoping() or StationMotion.Entering() then targetCamCFrame=cam.CFrame end
		if not StationMotion.Entering() and not StationMotion.Scoping() then
			local desiredPos = CamPosPart.Position:Lerp(boardPosition + Vector3.new(0, 1.95, 0.85), zoomAlpha)+mat.pan
			if scope.focus then
				local t=math.clamp((os.clock()-(scope.engagedAt or 0))/.50,0,1)
				local eyepiece=boardPosition+Vector3.new(.06,1.36,.36)
				desiredPos=eyepiece:Lerp(desiredFocus+Vector3.new(0,.90,.12),t*t*(3-2*t))
			end
			local desired = CFrame.lookAt(desiredPos, desiredFocus)
			targetCamCFrame = targetCamCFrame:Lerp(desired, math.clamp(dt * 10, 0, 1))
			cam.CFrame = targetCamCFrame
			scope.fov+=(scope.targetFov-scope.fov)*(1-math.exp(-dt*12))
			local baseFov=benchFieldOfView(cam,zoomAlpha)
			if scope.scale<1 then baseFov*=1-.84*zoomAlpha end
			local fov=if scope.focus then scope.fov else baseFov
			cam.FieldOfView+=(fov-cam.FieldOfView)*(1-math.exp(-dt*10))
		end
	end

	local rayRes, kind, inst = raycastTarget()
	currentAimTarget = inst
	if rayRes then
		lastCursorWorld = rayRes.Position
	end

	if mat.mode and rayRes and kind=="MatDrop" and not (scope.overTray and scope.overTray()) then
		local moving=mat.ghost or boardFolder
		if moving then moving:PivotTo(CFrame.new(rayRes.Position)) end
	end
	local st = getState and getState() or nil
	updateHoverTooltip(kind, inst, st)
	updateOscilloscopeFrame(dt, st)
	ext.Thermal.Update(dt, st, boardFolder, lastCursorWorld)
	if ext.usbDongle and ext.usbDongle.Parent and not ext.Flasher.IsOpen() then
		ext.usbDongle:Destroy()
		ext.usbDongle = nil
	end
	if cam then
		updatePadTagPositions(cam)
		if ext.guidePart and not ext.guideFrame then ext.guideFrame=ext.marker.new(padTagsLayer.Parent) end
		if ext.guideFrame then ext.marker.draw(ext.guideFrame,ext.guidePart,cam) end
	end

	-- Show/hide cursor tools depending on active toolMode
	setModelVisible(cursorIronModel, toolMode == "Iron")
	local fitted=Station:FindFirstChild("FittedToolSet")
	if fitted then setModelVisible(fitted.DockedHandpiece,toolMode~="Iron") end
	setModelVisible(cursorProbesModel, toolMode == "Meter")
	setModelVisible(cursorSyringeModel, toolMode == "Flux")
	setModelVisible(cursorScrewdriverModel, toolMode == "Screwdriver")
	setModelVisible(cursorWick,toolMode=="Braid")

	if toolMode == "Hands" and cursorHeldModel then
		local targetPos = lastCursorWorld + Vector3.new(0, .12*scope.scale, 0)
		local yaw = (BASE_YAW_OFFSET[heldItemId or ""] or 0) + heldYaw
		if kind == "MatDrop" and heldItemId and PCB_TO_BOARD_ID[heldItemId] then
			cursorHeldModel:PivotTo(CFrame.new(rayRes.Position))
		elseif kind == "CaseDrop" and isCaseItem(heldItemId) then
			cursorHeldModel:PivotTo(getBoardAnchorCFrame() * CFrame.new(0, 0.06, 0))
		elseif kind == "Socket" and inst then
			local seatY = SEAT_Y_OFFSET[heldItemId or ""] or 0.08
			local sx, sy, sz = inst.Position.X, inst.Position.Y - (inst.Size.Y * 0.5) + seatY + 0.05, inst.Position.Z
			cursorHeldModel:PivotTo(CFrame.new(sx, sy, sz) * CFrame.Angles(0, math.rad(yaw), 0))
		else
			cursorHeldModel:PivotTo(CFrame.new(targetPos) * CFrame.Angles(0, math.rad(yaw), 0))
		end
	elseif toolMode == "Iron" then
		if solderingPadPart and solderingPadId then
			positionSolderIronAt(solderingPadPart.Position, true)
			local elapsed = os.clock() - solderStartClock
			local tMin = solderTMin
			local tMax = solderTMax
			local bd = solderBurnDelta
			local sp = solderSetpointC
			local tempC = computeJointTempC(elapsed, tMin, tMax, bd, sp)
			local heatAlpha = math.clamp(elapsed / math.max(0.1, solderMaxScale), 0, 1)

			if cam and solderHeatGui and overlayRoot then
				local padSp = cam:WorldToScreenPoint(solderingPadPart.Position)
				local hudW = math.max(240, overlayRoot.AbsoluteSize.X)
				local hudH = math.max(240, overlayRoot.AbsoluteSize.Y)
				local x = math.clamp(padSp.X, 112, math.max(112, hudW - 112))
				local y = math.clamp(padSp.Y - 38, 118, math.max(118, hudH - 156))
				solderHeatGui.Position = UDim2.fromOffset(math.floor(x + 0.5), math.floor(y + 0.5))
			end

			local accentCol: Color3
			local borderCol: Color3
			local phaseText: string
			if elapsed < tMin then
				accentCol = Color3.fromRGB(108, 156, 194)
				borderCol = Color3.fromRGB(56, 74, 94)
				phaseText = "ПРОГРЕВ ПЛОЩАДКИ"
				local p = math.clamp(elapsed / math.max(0.05, tMin), 0, 1)
				if solderLiveMelt and solderLiveMelt.Parent then
					solderLiveMelt.Material = Enum.Material.Slate
					solderLiveMelt.Reflectance = 0.05
					solderLiveMelt.Color = Color3.fromRGB(138, 144, 152)
					solderLiveMelt.Size = Vector3.new(0.036 + 0.052 * p, 0.022 + 0.014 * p, 0.036 + 0.052 * p)*scope.scale
				end
				if solderLiveHalo and solderLiveHalo.Parent then
					solderLiveHalo.Color = Color3.fromRGB(108, 152, 186)
					solderLiveHalo.Transparency = 0.78 - 0.14 * p
				end
				if cursorIronSmoke then
					cursorIronSmoke.Rate = 10
				end
			elseif elapsed <= tMax then
				accentCol = Color3.fromRGB(110, 214, 166)
				borderCol = Color3.fromRGB(68, 152, 116)
				phaseText = "РАСПЛАВ · СМАЧИВАНИЕ"
				if solderLiveMelt and solderLiveMelt.Parent then
					solderLiveMelt.Material = Enum.Material.Metal
					solderLiveMelt.Reflectance = 0.72
					solderLiveMelt.Color = Color3.fromRGB(236, 244, 252)
					solderLiveMelt.Size = Vector3.new(0.110, 0.045, 0.110)*scope.scale
				end
				if solderLiveHalo and solderLiveHalo.Parent then
					solderLiveHalo.Color = Color3.fromRGB(110, 214, 166)
					solderLiveHalo.Transparency = 0.48
				end
				if cursorIronSmoke then
					cursorIronSmoke.Rate = 22
				end
			elseif elapsed <= tMax + bd then
				accentCol = Color3.fromRGB(238, 142, 68)
				borderCol = Color3.fromRGB(186, 102, 48)
				phaseText = "ИЗБЫТОК ТЕПЛА · НАПЛЫВ"
				local o = math.clamp((elapsed - tMax) / math.max(0.05, bd), 0, 1)
				if solderLiveMelt and solderLiveMelt.Parent then
					solderLiveMelt.Material = Enum.Material.Metal
					solderLiveMelt.Reflectance = 0.30
					solderLiveMelt.Color = Color3.fromRGB(196, 202, 212)
					solderLiveMelt.Size = Vector3.new(0.115 + 0.065 * o, 0.044, 0.112 + 0.020 * o)*scope.scale
				end
				if solderLiveHalo and solderLiveHalo.Parent then
					solderLiveHalo.Color = Color3.fromRGB(238, 142, 68)
					solderLiveHalo.Transparency = 0.36
				end
				if cursorIronSmoke then
					cursorIronSmoke.Rate = 40
				end
			else
				accentCol = Color3.fromRGB(232, 76, 76)
				borderCol = Color3.fromRGB(188, 56, 56)
				phaseText = "ПЕРЕГРЕВ · ДЕЛАМИНАЦИЯ"
				if solderLiveMelt and solderLiveMelt.Parent then
					solderLiveMelt.Material = Enum.Material.Slate
					solderLiveMelt.Reflectance = 0
					solderLiveMelt.Color = Color3.fromRGB(36, 24, 20)
					solderLiveMelt.Size = Vector3.new(0.165, 0.020, 0.165)*scope.scale
				end
				if solderLiveHalo and solderLiveHalo.Parent then
					solderLiveHalo.Color = Color3.fromRGB(232, 76, 76)
					solderLiveHalo.Transparency = 0.25
				end
				if cursorIronSmoke then
					cursorIronSmoke.Rate = 58
				end
			end

			local tempStr = string.format("%d°C", math.floor(tempC + 0.5))
			local tipSag = 12 * math.exp(-elapsed * 1.6) * math.clamp(elapsed / 0.15, 0, 1)
			local stationStr = string.format("%d°C", math.floor(sp - tipSag + 0.5))
			setStationLcdTemp(stationStr, nil)
			if solderHeatFill then
				solderHeatFill.Size = UDim2.new(math.max(0.008, heatAlpha), 0, 0, 4)
				solderHeatFill.BackgroundColor3 = accentCol
			end
			if solderHeatNeedle then
				solderHeatNeedle.Position = UDim2.new(heatAlpha, 0, 0.5, 0)
			end
			if solderHeatTempLabel then
				solderHeatTempLabel.Text = tempStr
				solderHeatTempLabel.TextColor3 = if elapsed < tMin then Color3.fromRGB(226, 236, 245) else accentCol
			end
			if solderHeatPhaseLabel then
				solderHeatPhaseLabel.Text = phaseText
				solderHeatPhaseLabel.TextColor3 = accentCol
			end
			if solderHeatTimeLabel then
				solderHeatTimeLabel.Text = string.format("%.2fс", elapsed)
			end
			if solderHeatRule then
				solderHeatRule.BackgroundColor3 = accentCol
			end
			if solderHeatStroke then
				solderHeatStroke.Color = borderCol
			end

			if cursorIronTip then
				cursorIronTip.Material = Enum.Material.Neon
				cursorIronTip.Color = Color3.fromRGB(255, math.clamp(120 + elapsed * 70, 120, 225), 35)
			end
		else
			positionSolderIronAt(lastCursorWorld, false)
		end
	elseif toolMode == "Meter" and cursorProbesModel then
		positionYUpToolAt(cursorProbesModel, lastCursorWorld + Vector3.new(0, .036*scope.scale, 0), 0.34)
	elseif toolMode == "Flux" and cursorSyringeModel then
		positionYUpToolAt(cursorSyringeModel, lastCursorWorld + Vector3.new(0, .04*scope.scale, 0), 0.31)
	elseif toolMode=="Braid" and cursorWick then
		local stroke=StationMotion.Stroke()
		cursorWick:PivotTo(CFrame.new(lastCursorWorld+Vector3.new(.015*stroke,.014*(1-stroke),0))*CFrame.Angles(0,.2*stroke,0))
	elseif toolMode == "Screwdriver" and cursorScrewdriverModel then
		positionYUpToolAt(cursorScrewdriverModel, lastCursorWorld + Vector3.new(0, .035*scope.scale, 0), 0.26)
	end
end

local function handleLeftClickDown(screenPoint: Vector2?)
	local rayRes, kind, inst = raycastTarget(screenPoint)

	if not rayRes or not inst then
		return
	end
	local st = getState and getState() or nil

	if mat.mode then
		if kind=="MatDrop" then
			local action=if mat.ghost then "StartBoard" else "MoveBoard"
			local result=invoke(action,{boardId=mat.mode,matX=rayRes.MatX,matZ=rayRes.MatZ})
			if result and result.ok then mat.cancel();mat.pan=Vector3.zero;Workbench3D.Refresh() end
		end
		return
	end
	if toolMode == "Hands" then
		if kind == "Tray" then
			local uid = inst:GetAttribute("TrayPartUid")
			local itemId = inst:GetAttribute("ItemId")
			if uid and itemId then
				selectedPartUid = uid
				if heldPartUid == uid then
					dropHeldPart()
				else
					heldPartUid = uid
					heldItemId = itemId
					heldYaw = 0
					rebuildHeldModel()
					SoundFX.Click(1.1)
				end
				Workbench3D.Refresh()
			end
		elseif kind == "MatDrop" then
			local targetBoardId = heldItemId and PCB_TO_BOARD_ID[heldItemId]
			if heldPartUid and targetBoardId then
				local pUid = heldPartUid
				dropHeldPart()
				lastTestResult = nil
				invoke("StartBoard", { boardId = targetBoardId, pcbPartUid = pUid, matX=rayRes.MatX, matZ=rayRes.MatZ })
			elseif heldPartUid then
				if pushToast then
					pushToast("Сначала возьмите плату PCB в левом лотке и положите её на коврик!", UIKit.Theme.Amber)
				end
			else
				if pushToast then
					pushToast("Кликните по плате PCB в левом лотке, затем перенесите её на коврик!", UIKit.Theme.Cyan)
				end
			end
		elseif kind == "CaseDrop" then
			if heldPartUid and isCaseItem(heldItemId) then
				local pUid = heldPartUid
				dropHeldPart()
				invoke("InstallCase", { partUid = pUid })
			end
		elseif kind == "Screw" then
			if pushToast then
				pushToast("Выберите отвёртку [6] для затяжки винтов", UIKit.Theme.Amber)
			end
		elseif kind == "Socket" then
			local sid = inst:GetAttribute("SocketId")
			local hasPlaced = inst:GetAttribute("HasPlacedPart") == true
			if heldPartUid and isCaseItem(heldItemId) then
				local pUid = heldPartUid
				dropHeldPart()
				invoke("InstallCase", { partUid = pUid })
			elseif heldPartUid and not hasPlaced then
				local pUid = heldPartUid
				local yaw = heldYaw
				dropHeldPart()
				local res = invoke("PlaceComponent", { partUid = pUid, socketId = sid, yawDeg = yaw })
				if res and not res.ok then
					-- Re-select gently isn't needed since tray still owns it on reject
				end
			elseif not heldPartUid and hasPlaced then
				invoke("RemoveComponent", { socketId = sid })
			end
		elseif heldPartUid then
			dropHeldPart()
			Workbench3D.Refresh()
		end
	elseif toolMode == "Meter" then
		if kind == "Tray" then
			local uid = inst:GetAttribute("TrayPartUid")
			selectedPartUid = uid
			if cursorProbesModel then
				positionYUpToolAt(cursorProbesModel, (inst :: BasePart).Position + Vector3.new(0, 0.06, 0), 0.34)
			end
			if autoMeter then local cfg=Components.List[inst:GetAttribute("ItemId")] if cfg then meterMode=cfg.ExpectedMode end end
			invoke("ProbeComponent", { partUid = uid, mode = meterMode })
		elseif kind == "Socket" then
			if autoMeter then local cfg=Components.List[inst:GetAttribute("ExpectedComponentId")] if cfg then meterMode=cfg.ExpectedMode end end
			invoke("ProbeSocket", {socketId=inst:GetAttribute("SocketId"),mode=meterMode})
		elseif kind == "Pad" then
			local pid = inst:GetAttribute("PadId")
			if cursorProbesModel then
				positionYUpToolAt(cursorProbesModel, (inst :: BasePart).Position + Vector3.new(0, 0.04, 0), 0.34)
			end
			if autoMeter then meterMode="Beep" end
			invoke("ProbeBoardPad", { padId = pid, mode = meterMode })
		end
	elseif toolMode == "Flux" then
		if kind == "Pad" then
			local pid = inst:GetAttribute("PadId")
			SoundFX.Flux()
			invoke("ApplyFlux", { padId = pid })
		end
	elseif toolMode == "Iron" then
		if kind == "Pad" and not solderingPadId then
			local pid = inst:GetAttribute("PadId")
			local activatedAt = os.clock()
			local res = invoke("BeginSolderPad", { padId = pid })
			if res and res.ok and pointerDown and isOpen and inst.Parent then
				solderingPadId = pid
				solderingPadPart = inst :: BasePart
				GarageAudio.SetSoldering(solderingPadPart.Position, lastBuiltToolId == "HotAirStation")
				solderStartClock = activatedAt
				if cursorIronSmoke then
					cursorIronSmoke.Enabled = true
				end
				local tMin, tMax, burnDelta, sp = Tools.GetHeatWindow(st and st.equippedTool, inst:GetAttribute("HasFlux") == true, st and st.stationTempC)
				createHeatGui(inst :: BasePart, tMin, tMax, burnDelta, sp)
			end
		end
	elseif toolMode == "Braid" then
		if kind == "Pad" then
			local pid = inst:GetAttribute("PadId")
			if inst:GetAttribute("PadState") == "Lifted" then
				invoke("RepairTraceJumper", { padId = pid })
			else
				invoke("CleanPad", { padId = pid })
			end
		end
	elseif toolMode == "Screwdriver" then
		if kind == "Screw" then
			local idx = tonumber(inst:GetAttribute("ScrewIndex"))
			local tight = inst:GetAttribute("Tightened") == true
			if idx and not tight then
				seatingScrewIndex = idx
				SoundFX.Screw()
				invoke("TightenScrew", { screwIndex = idx })
				seatingScrewIndex = nil
			elseif idx and tight and pushToast then
				pushToast(string.format("Винт #%d уже затянут", idx), UIKit.Theme.Green)
			end
		end
	end
end

local function toggleScope()
	if not scope.button or not scope.button.Visible or solderingPadId or StationMotion.Scoping() or StationMotion.Entering() then return end
	if mat.mode then return end
	mat.pan=Vector3.zero
	scope.active=not scope.active
	StationMotion.Scope(scope.active,getBoardAnchorCFrame().Position)
	scope.engagedAt=os.clock()+1.34
	scope.focus=nil
	scope.button.Text=if scope.active then "Назад [M]" else "Лупа [M]"
end
local function onInputBegan(input: InputObject, gameProcessed: boolean)
	if not isOpen or StationMotion.Scoping() or StationMotion.Entering() then return end
	if UserInputService:GetFocusedTextBox() then
		return
	end
	if input.KeyCode == Enum.KeyCode.Tab then
		if ext.Flasher.IsOpen() then ext.Flasher.Close(); return end
		if mat.mode then mat.cancel();boardFolder:PivotTo(getBoardAnchorCFrame());Workbench3D.Refresh();return end
		if heldPartUid then
			dropHeldPart()
			Workbench3D.Refresh()
		else
			Workbench3D.Close()
		end
		return
	end
	if gameProcessed then
		return
	end

	if mat.mode and input.UserInputType==Enum.UserInputType.Keyboard then return end
	if input.UserInputType == Enum.UserInputType.MouseButton1 then
		pointerDown = true
		handleLeftClickDown(Vector2.new(input.Position.X,input.Position.Y))
	elseif input.UserInputType == Enum.UserInputType.Touch and not pointerTouch then
		pointerTouch = input
		pointerDown = true
		handleLeftClickDown(Vector2.new(input.Position.X, input.Position.Y))
	elseif input.UserInputType == Enum.UserInputType.MouseButton2 then
		if heldPartUid then
			dropHeldPart()
			Workbench3D.Refresh()
		end
	elseif input.KeyCode == Enum.KeyCode.M then
		toggleScope()
	elseif input.KeyCode == Enum.KeyCode.T then
		local stNow = getState and getState() or nil
		if stNow and stNow.ownedEquipment and stNow.ownedEquipment.ThermalCam then
			local nextOn = not ext.Thermal.IsActive()
			ext.Thermal.SetActive(nextOn)
			SoundFX.ThermalToggle(nextOn)
			updateDockUI(stNow)
		end
	elseif input.KeyCode == Enum.KeyCode.R then
		if toolMode == "Hands" and heldPartUid then
			heldYaw = (heldYaw + 90) % 360
			SoundFX.Click(1.2)
			updateDockUI(getState and getState() or nil)
		end
	elseif input.KeyCode == Enum.KeyCode.Q or input.KeyCode == Enum.KeyCode.E then
		local order = { "V", "Ohm", "Beep" }
		autoMeter=false
		local idx = table.find(order, meterMode) or 1
		local step = if input.KeyCode == Enum.KeyCode.E then 1 else -1
		meterMode = order[((idx - 1 + step) % #order) + 1]
		toolMode = "Meter"
		Workbench3D.UpdateMeterLCD(meterMode, "—")
		SoundFX.Click(1.1)
		updateDockUI(getState and getState() or nil)
	elseif MODE_BY_NUM[input.KeyCode] then
		toolMode = MODE_BY_NUM[input.KeyCode]
		if toolMode ~= "Hands" then
			dropHeldPart()
		end
		stopSoldering(true)
		SoundFX.Click(1.0)
		updateDockUI(getState and getState() or nil)
	elseif input.KeyCode == Enum.KeyCode.Seven then
		invoke("RunBoardPowerTest")
	end
end

local function onInputEnded(input: InputObject)
	if input.UserInputType ~= Enum.UserInputType.MouseButton1 and input ~= pointerTouch then return end
	if input == pointerTouch then pointerTouch = nil end
	pointerDown = false
	if solderingPadId then stopSoldering(false) end
end

local function sceneSignature(state)
	local fields = {}
	for _, part in ipairs((state and state.inventory) or {}) do
		table.insert(fields, table.concat({ part.uid, part.itemId, tostring(part.inspected), tostring(part.defect), tostring(part.isRock) }, ":"))
	end
	local board = state and state.activeBoard
	if board then
		local scBits = {}
		for i = 1, 4 do
			scBits[i] = (board.screws and board.screws[i]) and "1" or "0"
		end
		local tele = board.telemetry
		table.insert(fields, table.concat({
			board.boardId,tostring(board.matX),tostring(board.matZ),
			tostring(board.quality),
			tostring(board.tested),
			tostring(board.flashed),
			tostring(board.isDonor),
			tostring(board.caseInstalled),
			tostring(board.cased),
			table.concat(scBits, ""),
			tostring(tele and tele.isShort or false),
			tostring(tele and tele.shortSocketId or ""),
		}, ":"))
		for _, slot in ipairs(board.sockets or {}) do
			local part = slot.placedPart
			table.insert(fields, slot.id .. ":" .. (part and part.uid or "") .. ":" .. (part and tostring(part.defect) or "") .. ":" .. tostring(slot.yawDeg) .. ":" .. tostring(slot.polarityOk))
		end
		for _, pad in ipairs(board.pads or {}) do
			table.insert(fields, pad.id .. ":" .. pad.state .. ":" .. tostring(pad.hasFlux) .. ":" .. tostring(pad.hasJumper) .. ":" .. tostring(pad.measuredState or ""))
		end
	end
	return table.concat(fields, "|")
end

function Workbench3D.Refresh()
	if not isOpen then
		return
	end
	local st = getState and getState() or nil
	local eqTool = (st and st.equippedTool) or "CheapIron"
	if eqTool ~= lastBuiltToolId and cursorFolder then
		buildCursorIron(eqTool)
	end
	syncStationDeskVisual(eqTool, st and st.stationTempC)
	-- Clear selection if item left tray
	if selectedPartUid and not findPartInState(st, selectedPartUid) then
		selectedPartUid = nil
	end
	if heldPartUid and not findPartInState(st, heldPartUid) then
		dropHeldPart()
	end
	local signature = sceneSignature(st)
	if signature ~= lastSceneSignature then
		lastSceneSignature = signature
		rebuildScene3D(st)
		local board = st and st.activeBoard
		local data = board and board.tested and board.telemetry
		if data and board.quality ~= "Poor" then
			local amps = data.volts > 0 and data.watts / data.volts or 0
			Workbench3D.UpdateLabPSU(string.format("%04.1f V", data.volts), string.format("%04.2f A", amps), "PASS", UIKit.Theme.Green)
		elseif data and data.isShort then
			Workbench3D.UpdateLabPSU("00.8 V", "3.00 A", "SHORT", UIKit.Theme.Red)
		elseif data then
			Workbench3D.UpdateLabPSU("00.0 V", "00.0 A", "FAULT", UIKit.Theme.Red)
		else
			Workbench3D.UpdateLabPSU("05.0 V", "0.00 A", "STBY", UIKit.Theme.Amber)
		end
	end
	renderPartActions(st)
	updateDockUI(st)
end

function Workbench3D.Init(parentGui: Instance, reqFn, getFn, toastFn, onCloseFn)
	sendRequest = reqFn
	getState = getFn
	pushToast = toastFn
	onClosedCallback = onCloseFn

	local root = UIKit.MakeFrame({
		Name = "WorkbenchOverlay",
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		Corner = false,
		Visible = false,
		ZIndex = 10,
		Parent = parentGui,
	})
	ext.Thermal.Init(root)
	ext.Flasher.Init(root, invoke, function()
		if ext.usbDongle and ext.usbDongle.Parent then
			ext.usbDongle:Destroy()
			ext.usbDongle = nil
		end
		Workbench3D.Refresh()
	end)

	ext.HUD.BuildOscilloscope(root)
	ext.HUD.BuildStationPanel(root, invoke)

	padTagsLayer = Instance.new("Frame")
	padTagsLayer.Name = "PadTagsLayer"
	padTagsLayer.Size = UDim2.fromScale(1, 1)
	padTagsLayer.BackgroundTransparency = 1
	padTagsLayer.Active = false
	padTagsLayer.ZIndex = 0
	padTagsLayer.Parent = root

	-- Compact status telemetry strip above centered tool hotbar (no full-width bottom wall)
	local infoStrip = UIKit.MakeFrame({
		Name = "InfoStrip",
		Size = UDim2.fromOffset(580, 34),
		Position = UDim2.new(0.5, 0, 1, -74),
		AnchorPoint = Vector2.new(0.5, 1),
		BackgroundColor3 = UIKit.Theme.Bg,
		BackgroundTransparency = 0,
		Stroke = true,
		StrokeColor = UIKit.Theme.Border,
		StrokeThickness = 2,
		Corner = false,
		Padding = 8,
		PaddingY = 4,
		Parent = root,
	})
	local function caption(name, text)
		return UIKit.MakeLabel({Name=name,Text=text,Visible=false,TextSize=10,Font=UIKit.FontBold,
			TextColor3=UIKit.Theme.Muted,Parent=infoStrip})
	end
	local readCaption=caption("ReadingCaption","ПОКАЗАНИЕ")
	local stepCaption=caption("ActionCaption","РАБОТА С ПЛАТОЙ")
	boardTelemetryLabel=UIKit.MakeLabel({Name="Telemetry",Text="",TextSize=12,Font=UIKit.FontBold,TextWrapped=false,Parent=infoStrip})
	boardTelemetryLabel.TextTruncate=Enum.TextTruncate.AtEnd
	hintLabel=UIKit.MakeLabel({Name="Hint",Text="",TextSize=12,TextColor3=UIKit.Theme.Text,TextWrapped=false,Parent=infoStrip})
	hintLabel.TextTruncate=Enum.TextTruncate.AtEnd
	for _,label in {readCaption,stepCaption,boardTelemetryLabel,hintLabel} do label.TextXAlignment=Enum.TextXAlignment.Left end
	journalToggle=UIKit.MakeButton({Name="ToggleReadings",Text="Журнал замеров",Size=UDim2.fromOffset(146,28),AnchorPoint=Vector2.new(0,0),Position=UDim2.new(0,16,0,56),Visible=false,Parent=root})
	journal=UIKit.MakeFrame({Name="RepairReadings",AnchorPoint=Vector2.new(0,0),Position=UDim2.new(0,16,0,88),Size=UDim2.fromOffset(220,210),BackgroundColor3=UIKit.Theme.Bg,Stroke=true,StrokeColor=UIKit.Theme.Border,StrokeThickness=2,Corner=false,Padding=10,Visible=false,Parent=root})
	local list=Instance.new("ScrollingFrame")
	list.BackgroundTransparency=1
	list.BorderSizePixel=0
	list.Size=UDim2.fromScale(1,1)
	list.CanvasSize=UDim2.new()
	list.AutomaticCanvasSize=Enum.AutomaticSize.Y
	list.ScrollBarThickness=3
	list.Parent=journal
	journalRows=UIKit.MakeLabel({Name="Components",Text="",Size=UDim2.new(1,-6,0,0),AutomaticSize=Enum.AutomaticSize.Y,TextSize=13,TextWrapped=true,TextXAlignment=Enum.TextXAlignment.Left,Parent=list})
	journalRows.RichText=true
	journalToggle.Activated:Connect(function()
		journalOpen=not journal.Visible
		Workbench3D.Refresh()
	end)
	local guidePanel=parentGui:FindFirstChild("FirstOrderGuide")
	local function arrangeJournal()
		local viewport=root.AbsoluteSize
		local x,y=16,56
		if guidePanel and guidePanel.Visible then
			local origin=guidePanel.AbsolutePosition-root.AbsolutePosition
			local size=guidePanel.AbsoluteSize
			x=math.round(origin.X)
			y=math.ceil(origin.Y+size.Y)+10
			local beside=math.ceil(origin.X+size.X)+12
			if viewport.Y-y<230 and beside+220+12<=viewport.X then
				x,y=beside,math.round(origin.Y)
			end
		end
		journalToggle.Position=UDim2.fromOffset(x,y)
		local listTop=y+journalToggle.Size.Y.Offset+6
		journal.Position=UDim2.fromOffset(x,listTop)
		journal.Size=UDim2.fromOffset(220,math.clamp(viewport.Y-listTop-86,44,260))
	end
	if guidePanel then
		for _,property in {"Visible","AbsoluteSize","AbsolutePosition"} do
			guidePanel:GetPropertyChangedSignal(property):Connect(arrangeJournal)
		end
	end
	local dockScale: UIScale? = nil
	local function arrangeReadout()
		arrangeJournal()
		local w = root.AbsoluteSize.X
		local sideReserve = if w >= 960 then 530 elseif w >= 760 then 280 else 24
		local maxW=math.max(280,math.min(580,w-sideReserve))
		local narrow=w<860
		infoStrip.Size=UDim2.fromOffset(if narrow then math.max(260,w-sideReserve) else maxW, if narrow then 48 else 32)
		boardTelemetryLabel.Position=UDim2.fromOffset(0,0)
		boardTelemetryLabel.Size=if narrow then UDim2.new(1,0,0,18) else UDim2.new(0.42,-6,1,0)
		hintLabel.Position=if narrow then UDim2.fromOffset(0,20) else UDim2.new(0.43,0,0,0)
		hintLabel.Size=if narrow then UDim2.new(1,0,0,18) else UDim2.new(0.57,0,1,0)
		if tooltipFrame then
			tooltipFrame.Size = UDim2.fromOffset(math.clamp(w - sideReserve, 260, 440), 50)
		end
		if dockScale and w > 0 then
			local clearDockW = if w >= 960 then (w - 500) else (w - 24)
			dockScale.Scale = math.clamp(clearDockW / 620, 0.72, 1.0)
		end
	end
	root:GetPropertyChangedSignal("AbsoluteSize"):Connect(arrangeReadout)
	arrangeReadout()

	partActionStrip = UIKit.MakeFrame({
		Name = "PartActionStrip",
		Size = UDim2.fromOffset(480, 36),
		Position = UDim2.new(0.5, 0, 1, -114),
		AnchorPoint = Vector2.new(0.5, 1),
		BackgroundColor3 = UIKit.Theme.Bg,
		BackgroundTransparency = 0,
		Stroke = true,
		StrokeColor = UIKit.Theme.BorderBright,
		StrokeThickness = 2,
		Corner = false,
		Padding = 6,
		Visible = false,
		Parent = root,
	})
	UIKit.MakeList(partActionStrip, 8, Enum.FillDirection.Horizontal).VerticalAlignment = Enum.VerticalAlignment.Center

	ext.contextStrip = UIKit.MakeFrame({
		Name = "ContextStrip",
		Size = UDim2.fromOffset(0, 34),
		AutomaticSize = Enum.AutomaticSize.X,
		Position = UDim2.new(0.5, 0, 1, -112),
		AnchorPoint = Vector2.new(0.5, 1),
		BackgroundColor3 = UIKit.Theme.Bg,
		BackgroundTransparency = 0,
		Stroke = true,
		StrokeColor = UIKit.Theme.BorderBright,
		StrokeThickness = 2,
		Corner = false,
		Padding = 4,
		Visible = false,
		Parent = root,
	})
	UIKit.MakeList(ext.contextStrip, 4, Enum.FillDirection.Horizontal).VerticalAlignment = Enum.VerticalAlignment.Center

	-- Hover tooltip (cleanly centered above InfoStrip)
	tooltipFrame = UIKit.MakeFrame({
		Name = "HoverTooltip",
		Size = UDim2.fromOffset(math.clamp(root.AbsoluteSize.X - 24, 280, 440), 50),
		Position = UDim2.new(0.5, 0, 1, -152),
		AnchorPoint = Vector2.new(0.5, 1),
		BackgroundColor3 = UIKit.Theme.Bg,
		BackgroundTransparency = 0,
		Stroke = true,
		StrokeColor = UIKit.Theme.BorderBright,
		StrokeThickness = 2,
		Corner = false,
		Padding = 8,
		Visible = false,
		Parent = root,
	})
	tooltipStroke = tooltipFrame:FindFirstChildOfClass("UIStroke")
	tooltipAccentBar = Instance.new("Frame")
	tooltipAccentBar.Name = "AccentBar"
	tooltipAccentBar.Visible = false
	tooltipAccentBar.Parent = tooltipFrame
	tooltipTitle = UIKit.MakeLabel({
		Text = "",
		Size = UDim2.new(1, 0, 0, 18),
		Position = UDim2.fromOffset(0, 0),
		TextSize = 13,
		Font = UIKit.FontBold,
		TextXAlignment = Enum.TextXAlignment.Left,
		Parent = tooltipFrame,
	})
	tooltipTitle.TextTruncate = Enum.TextTruncate.AtEnd
	tooltipSub = UIKit.MakeLabel({
		Text = "",
		Size = UDim2.new(1, 0, 0, 16),
		Position = UDim2.fromOffset(0, 18),
		TextSize = 11,
		TextXAlignment = Enum.TextXAlignment.Left,
		Parent = tooltipFrame,
	})
	tooltipSub.TextTruncate = Enum.TextTruncate.AtEnd

	-- Bottom Centered Compact Tool Hotbar
	local dockShell = UIKit.MakeFrame({
		Name = "ToolDockShell",
		Size = UDim2.fromOffset(0, 54),
		AutomaticSize = Enum.AutomaticSize.X,
		Position = UDim2.new(0.5, 0, 1, -14),
		AnchorPoint = Vector2.new(0.5, 1),
		BackgroundColor3 = UIKit.Theme.Bg,
		BackgroundTransparency = 0,
		Stroke = true,
		StrokeColor = UIKit.Theme.Border,
		StrokeThickness = 2,
		Corner = false,
		Padding = 4,
		Parent = root,
	})
	dockScale = Instance.new("UIScale")
	dockScale.Parent = dockShell
	arrangeReadout()
	local dock = Instance.new("Frame")
	dock.Name = "ToolDock"
	dock.BackgroundTransparency = 1
	dock.BorderSizePixel = 0
	dock.Size = UDim2.fromOffset(0, 44)
	dock.AutomaticSize = Enum.AutomaticSize.X
	dock.Parent = dockShell
	local dLayout = UIKit.MakeList(dock, 4, Enum.FillDirection.Horizontal)
	dLayout.VerticalAlignment = Enum.VerticalAlignment.Center

	local modes = {
		{ id = "Hands", label = "1 Руки", w = 64 },
		{ id = "Meter", label = "2 Тестер", w = 74 },
		{ id = "Flux", label = "3 Флюс", w = 64 },
		{ id = "Iron", label = "4 Паяльник", w = 84 },
		{ id = "Braid", label = "5 Оплётка", w = 76 },
		{ id = "Screwdriver", label = "6 Отвёртка", w = 80 },
	}
	for i, m in ipairs(modes) do
		local b = UIKit.MakeButton({
			Name = "Dock_" .. m.id,
			Text = m.label,
			Size = UDim2.fromOffset(m.w, 42),
			LayoutOrder = i*10,
			OnClick = function()
				toolMode = m.id
				if m.id ~= "Hands" then
					dropHeldPart()
				end
				stopSoldering(true)
				Workbench3D.Refresh()
			end,
			Parent = dock,
		})
		dockButtons[m.id] = b
	end

	-- Multimeter V / Ohm / Beep buttons inside compact ContextStrip
	for j, mKey in ipairs({ "Auto", "V", "Ohm", "Beep" }) do
		local txt = if mKey == "Auto" then "Авто" elseif mKey == "V" then "V" elseif mKey == "Ohm" then "Ω" else "♪"
		local sb = UIKit.MakeButton({
			Name = "SubMeter_" .. mKey,
			Text = if mKey=="Beep" then "Прозвонка" else txt,
			Size = UDim2.fromOffset(if mKey=="Beep" then 82 elseif mKey=="Auto" then 48 else 36, 26),
			LayoutOrder = 20 + j,
			Visible = false,
			OnClick = function()
				autoMeter = mKey=="Auto"
				if not autoMeter then meterMode = mKey end
				toolMode = "Meter"
				Workbench3D.UpdateMeterLCD(meterMode, "—")
				updateDockUI(getState and getState() or nil)
			end,
			Parent = ext.contextStrip,
		})
		meterSubButtons[mKey] = sb
	end

	-- Legacy refs disabled (temperature station panel now lives cleanly bottom-left via WorkbenchHUD)
	ext.tempWrap = nil
	ext.tempDown = nil
	ext.tempLbl = nil
	ext.tempUp = nil
	table.clear(ext.presets)

	rotateBtn = UIKit.MakeButton({
		Name = "BtnRotate",
		Text = "Повернуть [R]",
		Size = UDim2.fromOffset(124, 26),
		BackgroundColor3 = UIKit.Theme.Accent,
		LayoutOrder = 30,
		Visible = false,
		OnClick = function()
			heldYaw = (heldYaw + 90) % 360
			updateDockUI(getState and getState() or nil)
		end,
		Parent = ext.contextStrip,
	})

	startBoardBtn = UIKit.MakeButton({
		Name = "BtnStartBoard",
		Text = "Положить плату PCB",
		Size = UDim2.fromOffset(164, 40),
		BackgroundColor3 = UIKit.Theme.GreenDark,
		LayoutOrder = 59,
		OnClick = function()
			lastTestResult = nil
			local st = getState and getState() or nil
			local targetBoard = (st and st.activeOrder and st.activeOrder.boardId) or "Powerbank20k"
			if StationMotion.Scoping() or StationMotion.Entering() or solderingPadId then return end
			if mat.mode then
				mat.cancel()
				if boardFolder then boardFolder:PivotTo(getBoardAnchorCFrame()) end
			else
				if scope.active then StationMotion.ResetScope();scope.active=false;scope.focus=nil;scope.button.Text="Лупа [M]" end
				dropHeldPart();toolMode="Hands"
				local board=st and st.activeBoard
				mat.mode=if board then board.boardId else targetBoard
				if not board then mat.previewBuy(targetBoard,cursorFolder) end
				zoomTarget=0;mat.pan=Vector3.zero
			end
			Workbench3D.Refresh()
		end,
		Parent = dock,
	})

	testPowerBtn = UIKit.MakeButton({
		Name = "BtnPowerTest",
		Text = "7 Тест ЛБП",
		Size = UDim2.fromOffset(98, 26),
		BackgroundColor3 = UIKit.Theme.Amber,
		TextColor3 = Color3.fromRGB(20, 20, 20),
		TextSize = 12,
		LayoutOrder = 60,
		OnClick = function()
			invoke("RunBoardPowerTest")
		end,
		Parent = ext.contextStrip,
	})

	ext.flashBtn = UIKit.MakeButton({
		Name = "BtnFlashUSB",
		Text = "Прошить USB-C",
		Size = UDim2.fromOffset(118, 26),
		BackgroundColor3 = UIKit.Theme.Accent,
		TextSize = 12,
		LayoutOrder = 60,
		Visible = false,
		OnClick = function()
			local stNow = getState and getState() or nil
			local bNow = stNow and stNow.activeBoard
			if not bNow then return end
			if fxFolder and (not ext.usbDongle or not ext.usbDongle.Parent) then
				local cable = Instance.new("Model")
				cable.Name = "USBProgrammerDongle"
				local anchor = getBoardAnchorCFrame()
				local plug = Instance.new("Part")
				plug.Size = Vector3.new(0.26, 0.08, 0.16)
				plug.Material = Enum.Material.SmoothPlastic
				plug.Color = Color3.fromRGB(30, 41, 59)
				plug.Anchored = true; plug.CanCollide = false; plug.CanTouch = false
				plug.CFrame = anchor * CFrame.new(1.18, 0.09, 0.0)
				plug.Parent = cable
				local ledP = Instance.new("Part")
				ledP.Size = Vector3.new(0.05, 0.04, 0.05)
				ledP.Material = Enum.Material.Neon
				ledP.Color = UIKit.Theme.Cyan
				ledP.Anchored = true; ledP.CanCollide = false; ledP.CanTouch = false
				ledP.CFrame = anchor * CFrame.new(1.18, 0.14, 0.0)
				ledP.Parent = cable
				local cord = Instance.new("Part")
				cord.Size = Vector3.new(0.95, 0.04, 0.04)
				cord.Material = Enum.Material.SmoothPlastic
				cord.Color = Color3.fromRGB(15, 23, 42)
				cord.Anchored = true; cord.CanCollide = false; cord.CanTouch = false
				cord.CFrame = anchor * CFrame.new(1.72, 0.07, 0.05) * CFrame.Angles(0, 0.18, 0)
				cord.Parent = cable
				cable.Parent = fxFolder
				ext.usbDongle = cable
			end
			SoundFX.Click(1.2)
			ext.Flasher.Open(bNow)
		end,
		Parent = ext.contextStrip,
	})

	installCaseBtn = UIKit.MakeButton({
		Name = "BtnInstallCase",
		Text = "Надеть корпус",
		Size = UDim2.fromOffset(114, 26),
		BackgroundColor3 = UIKit.Theme.Accent,
		TextColor3 = UIKit.Theme.Text,
		TextSize = 12,
		LayoutOrder = 61,
		Visible = false,
		OnClick = function()
			invoke("InstallCase")
		end,
		Parent = ext.contextStrip,
	})

	packBoardBtn = UIKit.MakeButton({
		Name = "BtnPackBoard",
		Text = "Упаковать на склад",
		Size = UDim2.fromOffset(134, 26),
		BackgroundColor3 = UIKit.Theme.GreenDark,
		TextSize = 12,
		LayoutOrder = 62,
		OnClick = function()
			invoke("PackFinishedBoard")
		end,
		Parent = ext.contextStrip,
	})

	deliverBtn = UIKit.MakeButton({
		Name = "BtnDeliver",
		Text = "Сдать заказ",
		Size = UDim2.fromOffset(100, 26),
		BackgroundColor3 = UIKit.Theme.GreenDark,
		TextSize = 12,
		LayoutOrder = 63,
		OnClick = function()
			invoke("DeliverOrder")
		end,
		Parent = ext.contextStrip,
	})

	discardBtn = UIKit.MakeButton({
		Name = "BtnDiscard",
		Text = "Утиль",
		Size = UDim2.fromOffset(62, 26),
		BackgroundColor3 = UIKit.Theme.PanelAlt,
		TextSize = 12,
		LayoutOrder = 64,
		OnClick = function()
			lastTestResult = nil
			invoke("DiscardBoard")
		end,
		Parent = ext.contextStrip,
	})

	ext.thermalBtn = UIKit.MakeButton({
		Name = "BtnThermal",
		Text = "ИК [T]",
		Size = UDim2.fromOffset(58, 42),
		LayoutOrder = 46,
		Visible = false,
		Parent = dock,
		OnClick = function()
			local nextOn = not ext.Thermal.IsActive()
			ext.Thermal.SetActive(nextOn)
			SoundFX.ThermalToggle(nextOn)
			updateDockUI(getState and getState() or nil)
		end,
	})

	scope.button=UIKit.MakeButton({Name="Microscope",Text="Лупа [M]",Size=UDim2.fromOffset(74,42),
		LayoutOrder=45,Parent=dock,OnClick=toggleScope})
	local picker=UIKit.MakeFrame({Name="PartsTray",Size=UDim2.new(.22,0,.44,0),Position=UDim2.new(0,12,.50,0),AnchorPoint=Vector2.new(0,.5),BackgroundColor3=UIKit.Theme.Bg,Stroke=true,StrokeColor=UIKit.Theme.Border,StrokeThickness=2,Corner=false,Padding=8,Parent=root})
	local bounds=Instance.new("UISizeConstraint",picker)
	bounds.MinSize=Vector2.new(172,190);bounds.MaxSize=Vector2.new(258,320)
	local caption=UIKit.MakeLabel({Name="TrayTitle",Text="Лоток",TextSize=16,Size=UDim2.new(1,0,0,22),Parent=picker})
	local hint=UIKit.MakeLabel({Name="TrayAction",Text="Выберите деталь",TextSize=13,Size=UDim2.new(1,0,0,20),Position=UDim2.fromOffset(0,22),Parent=picker})
	local trayFilterRow = Instance.new("Frame")
	trayFilterRow.Name = "TrayFilters"
	trayFilterRow.Size = UDim2.new(1, 0, 0, 22)
	trayFilterRow.Position = UDim2.fromOffset(0, 44)
	trayFilterRow.BackgroundTransparency = 1
	trayFilterRow.Parent = picker
	UIKit.MakeList(trayFilterRow, 3, Enum.FillDirection.Horizontal)
	local trayFilterBtns: { [string]: TextButton } = {}
	for fIdx, fSpec in ipairs({ { id = "All", label = "Все" }, { id = "PCB", label = "PCB" }, { id = "Part", label = "Дет" }, { id = "Case", label = "Корп" } }) do
		local fb = UIKit.MakeButton({
			Name = "TrayFilter_" .. fSpec.id,
			Text = fSpec.label,
			Size = UDim2.new(0.25, -3, 1, 0),
			TextSize = 11,
			BackgroundColor3 = UIKit.Theme.PanelAlt,
			LayoutOrder = fIdx,
			OnClick = function()
				ext.trayFilter = fSpec.id
				SoundFX.Click(1.15)
				Workbench3D.Refresh()
			end,
			Parent = trayFilterRow,
		})
		trayFilterBtns[fSpec.id] = fb
	end
	startBoardBtn.Parent=picker;startBoardBtn.AnchorPoint=Vector2.new(0,1);startBoardBtn.Position=UDim2.fromScale(0,1);startBoardBtn.Size=UDim2.new(1,0,0,30)
	local navHint=UIKit.MakeLabel({Name="CameraKeys",Text="WASD · камера",TextSize=11,Size=UDim2.new(1,0,0,16),Position=UDim2.new(0,0,1,-48),Parent=picker})
	navHint.Visible=UserInputService.KeyboardEnabled
	local list=Instance.new("ScrollingFrame");list.Name="Components";list.Size=UDim2.new(1,0,1,-120);list.Position=UDim2.fromOffset(0,68)
	list.BackgroundTransparency=1;list.BorderSizePixel=0;list.ScrollBarThickness=4;list.AutomaticCanvasSize=Enum.AutomaticSize.Y;list.CanvasSize=UDim2.new();list.Active=true;list.Parent=picker
	ext.HUD.ConfigurePartsTray(picker, caption, hint, trayFilterRow, navHint, list, startBoardBtn)
	scope.overTray=function()
		local pos=UserInputService:GetMouseLocation()-game:GetService("GuiService"):GetGuiInset()
		local p=picker.AbsolutePosition;local d=pos-p
		return d.X>=0 and d.Y>=0 and d.X<picker.AbsoluteSize.X and d.Y<picker.AbsoluteSize.Y
	end
	local signature
	scope.refreshTray=function(state)
		local inventory=state and state.inventory or {}
		local key={tostring(heldPartUid),toolMode,tostring(mat.mode),ext.trayFilter}
		for _,p in inventory do table.insert(key,tostring(p.uid)..p.itemId..tostring(p.inspected)..tostring(p.defect)) end
		local current=table.concat(key,"|")
		if signature==current then return end
		signature=current
		for fId, fb in pairs(trayFilterBtns) do
			fb.BackgroundColor3 = if ext.trayFilter == fId then UIKit.Theme.Accent else UIKit.Theme.PanelAlt
		end
		for _,row in list:GetChildren() do if row:IsA("GuiObject") then row:Destroy() end end
		caption.Text="Лоток  ·  "..#inventory
		hint.Text=if mat.mode then "Нажмите на место укладки" elseif heldItemId and isCaseItem(heldItemId) then "Нажмите на плату"
			elseif heldItemId and PCB_TO_BOARD_ID[heldItemId] then "Нажмите на коврик"
			elseif heldPartUid then "Нажмите на гнездо платы"
			elseif #inventory==0 then "Лоток пуст" else "Нажмите, чтобы взять" 
		for index,part in inventory do
			local isPCB = PCB_TO_BOARD_ID[part.itemId] ~= nil
			local isCase = isCaseItem(part.itemId)
			if ext.trayFilter == "PCB" and not isPCB then continue end
			if ext.trayFilter == "Case" and not isCase then continue end
			if ext.trayFilter == "Part" and (isPCB or isCase) then continue end
			local cfg=Components.List[part.itemId]
			local name=cfg and cfg.ShortName or part.itemId
			local measure=if toolMode=="Meter" and cfg and cfg.ExpectedMode then cfg.ExpectedMode else nil
			local tmpl=ComponentModels:FindFirstChild(part.itemId)
			ext.HUD.CreateTrayCard(list, part, name, part.uid==heldPartUid, tmpl, measure, index, function()
				local live=findPartInState(getState(),part.uid)
				if not live then Workbench3D.Refresh();return end
				if mat.mode then mat.cancel();boardFolder:PivotTo(getBoardAnchorCFrame()) end
				selectedPartUid=live.uid;toolMode="Hands";heldPartUid=live.uid;heldItemId=live.itemId;heldYaw=0
				rebuildHeldModel();SoundFX.Click();Workbench3D.Refresh()
			end, function()
				if not findPartInState(getState(),part.uid) then Workbench3D.Refresh();return end
				if autoMeter and measure then meterMode=measure end
				selectedPartUid=part.uid;invoke("ProbeComponent",{partUid=part.uid,mode=meterMode})
			end)
		end
	end
	local zoomButton = UIKit.MakeButton({
		Name = "BtnZoomWorkbench",
		Text = "Приближение",
		Size = UDim2.fromOffset(110, 36),
		Position = UDim2.new(1, -12, 0, 90),
		AnchorPoint = Vector2.new(1, 0),
		BackgroundColor3 = UIKit.Theme.PanelAlt,
		Visible = UserInputService.TouchEnabled,
		OnClick = function()
			zoomTarget = if zoomTarget > 0.25 then 0 else preferredSolderZoom
			updateDockUI(getState and getState() or nil)
		end,
		Parent = root,
	})
	UserInputService:GetPropertyChangedSignal("TouchEnabled"):Connect(function()
		zoomButton.Visible = UserInputService.TouchEnabled
	end)



	local hl = Instance.new("Highlight")
	hl.Name = "WB3DHoverHighlight"
	hl.FillTransparency = 0.72
	hl.OutlineTransparency = 0
	hl.DepthMode = Enum.HighlightDepthMode.Occluded
	hl.Parent = root
	hoverHighlight = hl

	overlayRoot = root
end

function Workbench3D.Open()
	if isOpen or not overlayRoot then
		return
	end
	if not resolveStationRefs() then
		return
	end
	isOpen = true
	local entering=getState and getState()
	autoMeter=entering and entering.activeBoard and entering.activeBoard.repairOrderId~=nil or false
	if autoMeter then toolMode="Meter" end
	lastMeasurement=nil
	meterReference=nil
	lastSceneSignature = nil
	lastTestResult = nil
	lastCursorWorld = (DragPlane :: BasePart).Position + Vector3.new(0, 0.25, 0)
	ensureRuntimeFolders()

	buildCursorTools()

	local plr = Players.LocalPlayer
	local char = plr and plr.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if hum then
		savedWalkSpeed = hum.WalkSpeed
		savedJumpPower = hum.JumpPower
		hum.WalkSpeed = 0
		hum.JumpPower = 0
	end

	local cam = Workspace.CurrentCamera
	if cam then
		savedFov = cam.FieldOfView
		cam.CameraType = Enum.CameraType.Scriptable
		zoomAlpha = zoomTarget
		local destPos = CamPosPart.Position:Lerp(getBoardAnchorCFrame().Position + Vector3.new(0, 1.95, 0.85), zoomTarget)
		local destFocus = CamFocusPart.Position:Lerp(getBoardAnchorCFrame().Position + Vector3.new(0, 0.03, 0.04), zoomTarget)
		local destCF = CFrame.lookAt(destPos, destFocus)
		local destFov = benchFieldOfView(cam, zoomTarget)
		targetCamCFrame = destCF
		camFlyUntil=0
		StationMotion.Enter("Bench",destCF,destFov)
	end

	overlayRoot.Visible = true
	Workbench3D.UpdateMeterLCD(meterMode, "—")
	Workbench3D.Refresh()

	renderConn = RunService.RenderStepped:Connect(onRenderStep)
	inputBeganConn = UserInputService.InputBegan:Connect(onInputBegan)
	inputChangedConn = UserInputService.InputChanged:Connect(function(inp)
		if isOpen and inp.UserInputType == Enum.UserInputType.MouseWheel and not StationMotion.Scoping() and not (scope.overTray and scope.overTray()) then
			if scope.active then
				local fov=math.clamp(scope.targetFov-inp.Position.Z*1.5,7.5,18)
				if fov~=scope.targetFov then
					SoundFX.Play("MicroscopeWheel",if fov<scope.targetFov then 1.08 else .89,.13)
					scope.targetFov=fov
				end
				return
			end
			local sens = tonumber(ext.Settings.Get("zoomSensitivity")) or 1.0
			zoomTarget = math.clamp(zoomTarget + inp.Position.Z * 0.25 * sens, 0, 1)
			if autoZoomTriggered then
				preferredSolderZoom = math.clamp(zoomTarget, 0.25, 1.0)
			end
			updateDockUI(getState and getState() or nil)
		end
	end)
	inputEndedConn = UserInputService.InputEnded:Connect(onInputEnded)
end

function Workbench3D.SetZoom(val: number)
	zoomTarget = math.clamp(tonumber(val) or 0, 0, 1)
	if autoZoomTriggered then
		preferredSolderZoom = math.clamp(zoomTarget, 0.25, 1.0)
	end
	camFlyUntil = 0
	updateDockUI(getState and getState() or nil)
end

function Workbench3D.ResetZoom()
	zoomTarget = 0
	zoomAlpha = 0
	preferredSolderZoom = 0.65
	autoZoomTriggered = false
	hadActiveBoard = false
end

function Workbench3D.GetDebugState(): { [string]: any }
	return {
		isOpen = isOpen,
		zoomTarget = zoomTarget,
		zoomAlpha = math.floor(zoomAlpha * 1000) / 1000,
		preferredSolderZoom = preferredSolderZoom,
		autoZoomTriggered = autoZoomTriggered,
		tooltipPos = tooltipFrame and tostring(tooltipFrame.Position),
		tooltipAnchor = tooltipFrame and tostring(tooltipFrame.AnchorPoint),
	}
end

function Workbench3D.Close()
	if not isOpen then
		return
	end
	isOpen = false
	Workbench3D.GetFirstCue(nil, false)
	ext.Thermal.SetActive(false)
	ext.Flasher.Close()
	if ext.usbDongle and ext.usbDongle.Parent then
		ext.usbDongle:Destroy()
		ext.usbDongle = nil
	end
	mat.cancel();mat.pan=Vector3.zero
	StationMotion.Exit("Bench")
	StationMotion.ResetScope()
	local fitted=Station:FindFirstChild("FittedToolSet")
	if fitted then setModelVisible(fitted.DockedHandpiece,true) end
	journalOpen=nil
	scope.active=false
	scope.focus=nil
	if scope.button then scope.button.Text="Лупа [M]" end
	pointerDown = false
	pointerTouch = nil
	setHoveredPadTag(nil, nil)
	if padHoverRing then
		padHoverRing.Transparency = 1
	end
	if tooltipFrame then
		tooltipFrame.Visible = false
	end
	stopSoldering(true)
	dropHeldPart()
	selectedPartUid = nil

	if renderConn then
		renderConn:Disconnect()
		renderConn = nil
	end
	if inputBeganConn then
		inputBeganConn:Disconnect()
		inputBeganConn = nil
	end
	if inputChangedConn then
		inputChangedConn:Disconnect()
		inputChangedConn = nil
	end
	if inputEndedConn then
		inputEndedConn:Disconnect()
		inputEndedConn = nil
	end
	if hoverHighlight then
		hoverHighlight.Adornee = nil
	end
	if overlayRoot then
		overlayRoot.Visible = false
	end
	if runtimeFolder then
		runtimeFolder:Destroy()
		runtimeFolder = nil
		trayFolder = nil
		boardFolder = nil
		fxFolder = nil
		cursorFolder = nil
	end
	stationAccentFolder = nil
	lastBuiltToolId = nil
	lastStationSyncKey = nil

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

function Workbench3D.IsOpen(): boolean
	return isOpen
end

return Workbench3D
