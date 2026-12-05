local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")
local WorkshopMotion = {}
local GarageAudio = require(script.Parent:WaitForChild("GarageAudio"))

local idle = Color3.fromRGB(83, 169, 174)
local amber = Color3.fromRGB(245, 185, 87)
local green = Color3.fromRGB(113, 239, 166)
local red = Color3.fromRGB(248, 118, 97)
local traceColor = idle
local traceState = "STBY"
local traceText = "ОЖИДАНИЕ"
local started = false
local labels={}

local function rect(parent, name, color, position, size, zIndex)
	local element = Instance.new("Frame")
	element.Name = name
	element.BorderSizePixel = 0
	element.BackgroundColor3 = color
	element.Position = position
	element.Size = size
	element.ZIndex = zIndex or 1
	element.Parent = parent
	return element
end

local function paintStatus()
	for label in labels do
  if not label.Parent then labels[label]=nil;continue end
		label.Text = traceText
		label.TextColor3 = traceColor
	end
end

function WorkshopMotion.SetState(state)
	local board = state and state.activeBoard
	local data = board and board.tested and board.telemetry
	if data and board.quality == "Poor" then
		traceState, traceText, traceColor = "FAULT", "ОШИБКА ТЕСТА", red
	elseif data then
		traceState, traceText, traceColor = "PASS", string.format("%.1f В   %d Вт", data.volts, data.watts), green
	elseif board then
		traceState, traceText, traceColor = "BUILD", "СБОРКА", amber
	else
		traceState, traceText, traceColor = "STBY", "ОЖИДАНИЕ", idle
	end
	paintStatus()
end

local function createScope(plate)
	local previous = plate:WaitForChild("ScopeGui", 3)
	local gui = Instance.new("SurfaceGui")
	gui.Name = "LiveScope"
	gui.Face = if previous and previous:IsA("SurfaceGui") then previous.Face else Enum.NormalId.Front
	gui.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
	gui.CanvasSize = Vector2.new(320, 210)
	gui.LightInfluence = 0.05
	gui.MaxDistance = 45
	gui.Parent = plate
	if previous and previous:IsA("SurfaceGui") then previous.Enabled = false end

	local display = rect(gui, "Display", Color3.fromRGB(6, 24, 25), UDim2.new(), UDim2.fromScale(1, 1))
	local chart = rect(display, "Graph", Color3.fromRGB(9, 31, 32), UDim2.fromOffset(12, 44), UDim2.fromOffset(296, 144), 2)
	chart.ClipsDescendants = true
	for i=0,8 do
		rect(chart, "DivisionX", Color3.fromRGB(24, 57, 56), UDim2.fromOffset(i*37, 0), UDim2.fromOffset(1,144), 2)
	end
	for i=0,4 do
		rect(chart, "DivisionY", Color3.fromRGB(24, 57, 56), UDim2.fromOffset(0,i*36), UDim2.fromOffset(296,1), 2)
	end
	local label = Instance.new("TextLabel")
	labels[label]=true
	label.Name = "Status"
	label.Size = UDim2.fromOffset(296, 36)
	label.Position = UDim2.fromOffset(12, 4)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.RobotoMono
	label.TextSize = 27
	label.TextXAlignment = Enum.TextXAlignment.Left
	label.ZIndex = 3
	label.Parent = display
	local segments = {}
	for n=1,24 do
		local dash = rect(chart, "Trace", traceColor, UDim2.new(), UDim2.fromOffset(2, 4), 4)
		dash.AnchorPoint = Vector2.new(0.5, 0.5)
		segments[n] = dash
	end
	paintStatus()
	return segments
end

local registered=setmetatable({},{__mode="k"})
local function attach(workshop)
 if registered[workshop] then return end
 registered[workshop]=true
	local station = workshop:WaitForChild("WorkbenchStation", 10)
	local upgrade = station and station:WaitForChild("WorkbenchUpgrade", 5)
	local scope = upgrade and upgrade:WaitForChild("Oscilloscope", 5)
	local plate = scope and scope:WaitForChild("ScopeScreenPlate", 5)
	local eq=workshop:FindFirstChild("Equipment")
 local refit=not eq and workshop:WaitForChild("GarageRefit",10)
	local segments = plate and createScope(plate)
	local rotors = {}
	if refit then
		for _, part in ipairs(refit:GetDescendants()) do
			local axis = part:GetAttribute("SpinAxisLocal")
			if part:IsA("MeshPart") and typeof(axis) == "Vector3" then
				local isComputer = part.Name:match("^TF_PC") ~= nil
				table.insert(rotors, {
					part = part, home = part:GetPivot(),
					axis = axis, isComputer = isComputer,
					velocity = if isComputer then 10 else 7.4, angle = 0, speed = 0,
				})
			end
		end
	end
	if eq then
  for _,spec in {{"ExtractionFan",false,8.8},{"ComputerFan",true,13.5}} do
   local ref=eq:FindFirstChild(spec[1])
   local part=ref and ref.Value
   if part then table.insert(rotors,{part=part,home=part:GetPivot(),axis=part:GetAttribute("SpinAxisLocal") or Vector3.zAxis,isComputer=spec[2],velocity=spec[3],angle=0,speed=0}) end
  end
 end
 local caseLED=if eq then eq.PowerIndicator.Value else refit and refit:FindFirstChild("TF_PCLed_Light",true)
	local caseLight = caseLED and caseLED:FindFirstChild("InteriorGlow", true)
	local lastPowered
	if not segments and #rotors == 0 then return end

	local lastFrame = os.clock()
	local conn
 conn=RunService.Heartbeat:Connect(function()
  if not workshop.Parent then conn:Disconnect();registered[workshop]=nil;return end
		local now = os.clock()
		local dt = now - lastFrame
		if dt < 1 / 30 then return end
		lastFrame = now
		dt = math.min(dt, .1)

		local view = Workspace.CurrentCamera
		if not view then return end
		local powered = GarageAudio.IsComputerPowered(workshop)
		if powered ~= lastPowered then
			lastPowered = powered
			if caseLED then
				caseLED.Color = if powered then Color3.fromRGB(193, 222, 203) else Color3.fromRGB(52, 66, 62)
				caseLED.Material = if powered then Enum.Material.Neon else Enum.Material.SmoothPlastic
			end
			if caseLight then caseLight.Enabled = powered end
		end
		for _, rotor in ipairs(rotors) do
			if rotor.part.Parent and (view.CFrame.Position - rotor.home.Position).Magnitude < 45 then
				local target = if not rotor.isComputer or powered then rotor.velocity else 0
				local change = 15 * dt
				local speed = rotor.speed + math.clamp(target - rotor.speed, -change, change)
				if speed ~= 0 then
					rotor.angle = (rotor.angle + speed * dt) % (2 * math.pi)
					rotor.part:PivotTo(rotor.home * CFrame.fromAxisAngle(rotor.axis, rotor.angle))
				end
				rotor.speed = speed
			end
		end
		if not segments or not plate.Parent or (view.CFrame.Position - plate.Position).Magnitude > 35 then return end

		local function level(n)
			local phase = n * 0.49 - now * 4.2
			if traceState == "PASS" then return 72 + 36 * math.tanh(2.7 * math.sin(phase)) end
			if traceState == "FAULT" then return 72 + 34 * math.sin(phase * 1.9) * math.sin(phase * 0.5) end
			return 72 + (traceState == "BUILD" and 13 or 3) * math.sin(phase)
		end
		local y1 = level(0)
		local segmentWidth = 294 / #segments
		for index, dash in ipairs(segments) do
			local y2 = level(index)
			local dy = y2 - y1
			dash.Position = UDim2.fromOffset(1 + (index - 0.5) * segmentWidth, (y1 + y2) / 2)
			dash.Size = UDim2.fromOffset(math.sqrt(segmentWidth ^ 2 + dy ^ 2) + 1, 3)
			dash.Rotation = math.deg(math.atan2(dy, segmentWidth))
			dash.BackgroundColor3 = traceColor
			y1 = y2
		end
	end)
end

function WorkshopMotion.Start()
 if started then return end
 started=true
 local tags=game:GetService("CollectionService")
 tags:GetInstanceAddedSignal("PlayableWorkshop"):Connect(function(room) task.defer(attach,room) end)
 for _,room in tags:GetTagged("PlayableWorkshop") do task.defer(attach,room) end
end
return WorkshopMotion