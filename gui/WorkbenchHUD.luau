local UIKit = require(script.Parent:WaitForChild("UIKit"))
local SoundFX = require(script.Parent:WaitForChild("SoundFX"))

local WorkbenchHUD = {}

local oscFrame: Frame? = nil
local oscHeaderLbl: TextLabel? = nil
local oscFooterLbl: TextLabel? = nil
local oscDots: { Frame } = {}
local oscPhase = 0
local oscAccum = 0

local stFrame: Frame? = nil
local stWattLbl: TextLabel? = nil
local stTempLbl: TextLabel? = nil
local stBadgeLbl: TextLabel? = nil
local stNeedle: Frame? = nil
local stPresetRow: Frame? = nil
local stFixedLbl: TextLabel? = nil
local stPresets: { [number]: TextButton } = {}

function WorkbenchHUD.BuildOscilloscope(root: Frame)
	if oscFrame and oscFrame.Parent then
		oscFrame:Destroy()
	end
	table.clear(oscDots)

	local box = UIKit.MakeFrame({
		Name = "OscilloscopePanel",
		Size = UDim2.fromOffset(252, 132),
		Position = UDim2.new(1, -12, 0, 54),
		AnchorPoint = Vector2.new(1, 0),
		BackgroundColor3 = Color3.fromRGB(214, 210, 201),
		Stroke = true,
		StrokeColor = Color3.fromRGB(110, 106, 97),
		StrokeThickness = 2,
		Corner = false,
		Padding = 8,
		Parent = root,
	})
	oscFrame = box

	UIKit.MakeLabel({
		Text = "ОСЦИЛЛОГРАФ DS-102",
		Size = UDim2.new(1, -90, 0, 16),
		Font = UIKit.FontMono,
		TextSize = 11,
		TextColor3 = UIKit.Theme.Ink,
		Parent = box,
	})
	oscHeaderLbl = UIKit.MakeLabel({
		Text = "CH1 5.0V",
		Size = UDim2.fromOffset(88, 16),
		Position = UDim2.fromScale(1, 0),
		AnchorPoint = Vector2.new(1, 0),
		Font = UIKit.FontMono,
		TextSize = 11,
		TextXAlignment = Enum.TextXAlignment.Right,
		TextColor3 = UIKit.Theme.InkMuted,
		Parent = box,
	})

	local crt = UIKit.MakeFrame({
		Name = "CRTScreen",
		Size = UDim2.new(1, -42, 1, -20),
		Position = UDim2.fromOffset(0, 20),
		BackgroundColor3 = Color3.fromRGB(19, 27, 22),
		Stroke = true,
		StrokeColor = Color3.fromRGB(74, 72, 67),
		StrokeThickness = 2,
		Corner = false,
		ClipsDescendants = true,
		Parent = box,
	})

	for _, yF in ipairs({ 0.25, 0.5, 0.75 }) do
		local g = Instance.new("Frame")
		g.BorderSizePixel = 0
		g.BackgroundColor3 = Color3.fromRGB(34, 56, 43)
		g.Size = UDim2.new(1, 0, 0, 1)
		g.Position = UDim2.fromScale(0, yF)
		g.Parent = crt
	end
	for _, xF in ipairs({ 0.25, 0.5, 0.75 }) do
		local g = Instance.new("Frame")
		g.BorderSizePixel = 0
		g.BackgroundColor3 = Color3.fromRGB(34, 56, 43)
		g.Size = UDim2.new(0, 1, 1, 0)
		g.Position = UDim2.fromScale(xF, 0)
		g.Parent = crt
	end

	local count = 28
	for i = 1, count do
		local dot = Instance.new("Frame")
		dot.Name = "Trace_" .. tostring(i)
		dot.BorderSizePixel = 0
		dot.Size = UDim2.fromOffset(6, 3)
		dot.AnchorPoint = Vector2.new(0, 0.5)
		dot.Position = UDim2.fromScale((i - 1) / count, 0.5)
		dot.BackgroundColor3 = Color3.fromRGB(69, 196, 108)
		dot.ZIndex = 3
		dot.Parent = crt
		table.insert(oscDots, dot)
	end

	oscFooterLbl = UIKit.MakeLabel({
		Text = "CH1 STBY · READY",
		Size = UDim2.new(1, -8, 0, 14),
		Position = UDim2.new(0, 4, 1, -2),
		AnchorPoint = Vector2.new(0, 1),
		Font = UIKit.FontMono,
		TextSize = 10,
		TextColor3 = Color3.fromRGB(69, 196, 108),
		ZIndex = 4,
		Parent = crt,
	})

	local knobs = UIKit.MakeFrame({
		Name = "KnobsCol",
		Size = UDim2.new(0, 36, 1, -20),
		Position = UDim2.new(1, 0, 0, 20),
		AnchorPoint = Vector2.new(1, 0),
		BackgroundTransparency = 1,
		Corner = false,
		Parent = box,
	})
	for kIdx, rot in ipairs({ -35, 18, 60 }) do
		local k = UIKit.MakeFrame({
			Size = UDim2.fromOffset(26, 26),
			Position = UDim2.new(0.5, 0, 0, (kIdx - 1) * 32 + 4),
			AnchorPoint = Vector2.new(0.5, 0),
			BackgroundColor3 = Color3.fromRGB(58, 60, 64),
			Stroke = true,
			StrokeColor = UIKit.Theme.Ink,
			StrokeThickness = 2,
			Corner = false,
			Parent = knobs,
		})
		local ptr = Instance.new("Frame")
		ptr.BorderSizePixel = 0
		ptr.Size = UDim2.fromOffset(3, 10)
		ptr.Position = UDim2.new(0.5, 0, 0.5, -2)
		ptr.AnchorPoint = Vector2.new(0.5, 1)
		ptr.BackgroundColor3 = UIKit.Theme.Text
		ptr.Rotation = rot
		ptr.Parent = k
	end

	local function fitOsc()
		if box.Parent and root.AbsoluteSize.X > 0 then
			local w = root.AbsoluteSize.X
			box.Visible = w >= 760
			box.Position = UDim2.new(1, -12, 0, if w < 980 then 92 else 54)
		end
	end
	root:GetPropertyChangedSignal("AbsoluteSize"):Connect(fitOsc)
	fitOsc()
end

function WorkbenchHUD.UpdateOscilloscope(dt: number, kind: string, col: Color3, headerTxt: string, amp: number, freqMult: number)
	if not oscFrame or not oscFrame.Visible or #oscDots == 0 then
		return
	end
	oscPhase += dt * 4.5
	oscAccum += dt
	if oscAccum < 0.05 then
		return
	end
	oscAccum = 0

	if oscFooterLbl then
		oscFooterLbl.Text = headerTxt
		oscFooterLbl.TextColor3 = col
	end
	if oscHeaderLbl then
		oscHeaderLbl.Text = if kind == "ocp" then "OCP TRIP" elseif kind == "dc" then "DC RAIL" else "CH1 5.0V"
	end

	local n = #oscDots
	local swing = 0.34 * amp
	for i, dot in ipairs(oscDots) do
		local x = (i / n) * math.pi * 2 * freqMult + oscPhase
		local yVal = 0
		if kind == "sin" then
			yVal = math.sin(x)
		elseif kind == "sin_noise" then
			yVal = math.clamp(math.sin(x) * 1.25, -0.82, 0.82) + math.sin(x * 7.3 + oscPhase * 2.1) * 0.20
		elseif kind == "pwm" then
			yVal = if math.sin(x) >= 0 then 0.85 else -0.85
		elseif kind == "pwm_noise" then
			yVal = (if math.sin(x) >= 0 then 0.70 else -0.70) + math.sin(x * 5.7 + oscPhase * 3.0) * 0.30
		elseif kind == "ocp" then
			local pIdx = (math.floor(oscPhase * 2.2) % n) + 1
			yVal = if i == pIdx then -0.95 elseif i == pIdx + 1 then 0.45 else -0.06
		else
			yVal = -0.18 + math.sin(x * 2.1) * 0.08
		end
		dot.Position = UDim2.fromScale((i - 1) / n, math.clamp(0.46 - yVal * swing, 0.14, 0.78))
		dot.BackgroundColor3 = col
	end
end

function WorkbenchHUD.BuildStationPanel(root: Frame, invokeFn: (string, { [string]: any }?) -> ())
	if stFrame and stFrame.Parent then
		stFrame:Destroy()
	end
	table.clear(stPresets)

	local panel = UIKit.MakeFrame({
		Name = "SolderStationPanel",
		Size = UDim2.fromOffset(232, 154),
		Position = UDim2.new(0, 12, 1, -14),
		AnchorPoint = Vector2.new(0, 1),
		BackgroundColor3 = Color3.fromRGB(35, 37, 41),
		Stroke = true,
		StrokeColor = Color3.fromRGB(72, 75, 82),
		StrokeThickness = 2,
		Corner = false,
		Padding = 12,
		Parent = root,
	})
	stFrame = panel

	UIKit.MakeLabel({
		Text = "ПАЯЛЬНАЯ СТАНЦИЯ",
		Size = UDim2.new(1, -56, 0, 16),
		Font = UIKit.FontBold,
		TextSize = 11,
		TextColor3 = UIKit.Theme.Muted,
		Parent = panel,
	})
	stWattLbl = UIKit.MakeLabel({
		Text = "40 Вт",
		Size = UDim2.fromOffset(54, 16),
		Position = UDim2.fromScale(1, 0),
		AnchorPoint = Vector2.new(1, 0),
		Font = UIKit.FontMono,
		TextSize = 12,
		TextXAlignment = Enum.TextXAlignment.Right,
		TextColor3 = UIKit.Theme.Muted,
		Parent = panel,
	})

	local lcd = UIKit.MakeFrame({
		Name = "LCDReadout",
		Size = UDim2.new(1, 0, 0, 46),
		Position = UDim2.fromOffset(0, 22),
		BackgroundColor3 = Color3.fromRGB(18, 23, 20),
		Stroke = true,
		StrokeColor = Color3.fromRGB(61, 66, 73),
		StrokeThickness = 2,
		Corner = false,
		Padding = 8,
		PaddingY = 4,
		Parent = panel,
	})
	stTempLbl = UIKit.MakeLabel({
		Text = "340°C",
		Size = UDim2.new(1, -78, 1, 0),
		Font = UIKit.FontMono,
		TextSize = 28,
		TextColor3 = UIKit.Theme.Text,
		Parent = lcd,
	})
	stBadgeLbl = UIKit.MakeLabel({
		Text = "НОРМА",
		Size = UDim2.fromOffset(70, 22),
		Position = UDim2.new(1, 0, 0.5, 0),
		AnchorPoint = Vector2.new(1, 0.5),
		BackgroundTransparency = 0,
		BackgroundColor3 = UIKit.Theme.GreenDark,
		Font = UIKit.FontMono,
		TextSize = 11,
		TextXAlignment = Enum.TextXAlignment.Center,
		TextColor3 = UIKit.Theme.Text,
		Parent = lcd,
	})

	local bar = UIKit.MakeFrame({
		Name = "HeatZonesBar",
		Size = UDim2.new(1, 0, 0, 12),
		Position = UDim2.fromOffset(0, 76),
		BackgroundColor3 = Color3.fromRGB(20, 22, 25),
		Stroke = true,
		StrokeColor = UIKit.Theme.Border,
		Corner = false,
		Parent = panel,
	})
	UIKit.MakeFrame({ Size = UDim2.fromScale(0.35, 1), BackgroundColor3 = UIKit.Theme.Accent, Corner = false, Parent = bar })
	UIKit.MakeFrame({ Size = UDim2.fromScale(0.32, 1), Position = UDim2.fromScale(0.35, 0), BackgroundColor3 = UIKit.Theme.GreenDark, Corner = false, Parent = bar })
	UIKit.MakeFrame({ Size = UDim2.fromScale(0.33, 1), Position = UDim2.fromScale(0.67, 0), BackgroundColor3 = UIKit.Theme.RedDark, Corner = false, Parent = bar })

	stNeedle = Instance.new("Frame")
	stNeedle.BorderSizePixel = 0
	stNeedle.Size = UDim2.fromOffset(4, 16)
	stNeedle.AnchorPoint = Vector2.new(0.5, 0.5)
	stNeedle.Position = UDim2.fromScale(0.53, 0.5)
	stNeedle.BackgroundColor3 = UIKit.Theme.Text
	stNeedle.ZIndex = 5
	stNeedle.Parent = bar

	for _, sc in ipairs({
		{ t = "250°", x = 0, a = Enum.TextXAlignment.Left },
		{ t = "340°", x = 0.5, a = Enum.TextXAlignment.Center },
		{ t = "420°", x = 1, a = Enum.TextXAlignment.Right },
	}) do
		UIKit.MakeLabel({
			Text = sc.t,
			Size = UDim2.fromOffset(40, 14),
			Position = UDim2.new(sc.x, if sc.x == 0.5 then -20 elseif sc.x == 1 then -40 else 0, 0, 91),
			Font = UIKit.FontMono,
			TextSize = 10,
			TextXAlignment = sc.a,
			TextColor3 = UIKit.Theme.Muted,
			Parent = panel,
		})
	end

	local pRow = UIKit.MakeFrame({
		Name = "PresetRow",
		Size = UDim2.new(1, 0, 0, 26),
		Position = UDim2.new(0, 0, 1, 0),
		AnchorPoint = Vector2.new(0, 1),
		BackgroundTransparency = 1,
		Corner = false,
		Parent = panel,
	})
	stPresetRow = pRow
	UIKit.MakeList(pRow, 6, Enum.FillDirection.Horizontal)
	for idx, presetC in ipairs({ 300, 340, 370 }) do
		local btn = UIKit.MakeButton({
			Name = "StationPreset_" .. tostring(presetC),
			Text = tostring(presetC) .. "°",
			Size = UDim2.new(1 / 3, -4, 1, 0),
			BackgroundColor3 = UIKit.Theme.PanelAlt,
			StrokeColor = UIKit.Theme.BorderBright,
			Font = UIKit.FontMono,
			TextSize = 12,
			LayoutOrder = idx,
			OnClick = function()
				SoundFX.Click(1.1)
				invokeFn("SetStationTemp", { tempC = presetC })
			end,
			Parent = pRow,
		})
		stPresets[presetC] = btn
	end

	stFixedLbl = UIKit.MakeLabel({
		Text = "Фикс. нагрев · апгрейд в тумбе",
		Size = UDim2.new(1, 0, 0, 24),
		Position = UDim2.new(0, 0, 1, 0),
		AnchorPoint = Vector2.new(0, 1),
		Font = UIKit.FontSans,
		TextSize = 12,
		TextXAlignment = Enum.TextXAlignment.Center,
		TextColor3 = UIKit.Theme.Muted,
		Visible = false,
		Parent = panel,
	})
end

function WorkbenchHUD.UpdateStationPanel(toolId: string, toolCfg: { [string]: any }, curTemp: number, visible: boolean)
	if not stFrame then
		return
	end
	local narrow = stFrame.Parent and (stFrame.Parent :: Frame).AbsoluteSize.X < 960
	stFrame.Visible = visible and not narrow
	if not stFrame.Visible then
		return
	end
	if stWattLbl then
		stWattLbl.Text = if toolId == "HotAirStation" then "650 Вт" elseif toolId == "SolderStation" then "75 Вт" else "40 Вт"
	end
	if stTempLbl then
		stTempLbl.Text = string.format("%d°C", math.round(curTemp))
	end
	if stBadgeLbl then
		local inOpt = curTemp >= 315 and curTemp <= 365
		stBadgeLbl.Text = if not toolCfg.CanAdjustTemp then "ФИКС." elseif inOpt then "НОРМА" elseif curTemp < 315 then "НИЗК." else "ВЫСОК."
		stBadgeLbl.BackgroundColor3 = if not toolCfg.CanAdjustTemp then UIKit.Theme.PanelAlt elseif inOpt then UIKit.Theme.GreenDark elseif curTemp < 315 then UIKit.Theme.Accent else UIKit.Theme.Primary
	end
	if stNeedle then
		local alpha = math.clamp((curTemp - 250) / 170, 0.03, 0.97)
		stNeedle.Position = UDim2.fromScale(alpha, 0.5)
	end
	local canAdj = toolCfg.CanAdjustTemp == true
	if stPresetRow then stPresetRow.Visible = canAdj end
	if stFixedLbl then stFixedLbl.Visible = not canAdj end
	if canAdj then
		for pC, btn in pairs(stPresets) do
			local match = (math.round(curTemp) == pC)
			btn.BackgroundColor3 = if match then UIKit.Theme.Primary else UIKit.Theme.PanelAlt
		end
	end
end

function WorkbenchHUD.ConfigurePartsTray(picker: Frame, caption: TextLabel, hint: TextLabel, filterRow: Frame, navHint: TextLabel, list: ScrollingFrame, startBoardBtn: TextButton)
	picker.AnchorPoint = Vector2.new(1, 0)
	local cons = picker:FindFirstChildOfClass("UISizeConstraint")
	if cons then
		cons.MinSize = Vector2.new(220, 160)
		cons.MaxSize = Vector2.new(252, 430)
	end
	local function fitTray()
		local parent = picker.Parent
		if not parent or not parent:IsA("GuiObject") then return end
		local w = parent.AbsoluteSize.X
		local h = parent.AbsoluteSize.Y
		if w <= 0 or h <= 0 then return end
		local topY = if w < 760 then 92 elseif w < 980 then 230 else 192
		local availH = math.max(160, h - topY - 76)
		picker.Position = UDim2.new(1, -12, 0, topY)
		picker.Size = UDim2.fromOffset(252, math.min(430, availH))
	end
	if picker.Parent then
		picker.Parent:GetPropertyChangedSignal("AbsoluteSize"):Connect(fitTray)
	end
	fitTray()

	caption.TextSize = 14
	caption.Font = UIKit.FontBold
	hint.TextSize = 12
	hint.TextColor3 = UIKit.Theme.Muted
	hint.Position = UDim2.fromOffset(0, 20)
	filterRow.Position = UDim2.fromOffset(0, 40)

	for _, ch in ipairs(list:GetChildren()) do
		if ch:IsA("UIListLayout") then
			ch:Destroy()
		end
	end
	local grid = Instance.new("UIGridLayout")
	grid.CellSize = UDim2.new(0.5, -4, 0, 68)
	grid.CellPadding = UDim2.fromOffset(6, 6)
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = list

	list.Position = UDim2.fromOffset(0, 68)
	list.Size = UDim2.new(1, 0, 1, -120)
	navHint.Position = UDim2.new(0, 0, 1, -50)
	startBoardBtn.Size = UDim2.new(1, 0, 0, 30)
end

function WorkbenchHUD.CreateTrayCard(list: ScrollingFrame, part: { [string]: any }, name: string, isHeld: boolean, tmpl: Model?, measureMode: string?, index: number, onPick: () -> (), onMeasure: () -> ()): Frame
	local card = UIKit.MakeButton({
		Name = "Pick_" .. tostring(part.uid),
		Text = "",
		Size = UDim2.fromOffset(120, 68),
		BackgroundColor3 = if isHeld then UIKit.Theme.Primary else UIKit.Theme.Card,
		StrokeColor = if isHeld then UIKit.Theme.BorderBright else UIKit.Theme.Border,
		LayoutOrder = index,
		OnClick = onPick,
		Parent = list,
	})

	local vpFrame = UIKit.MakeFrame({
		Name = "ModelFrame",
		Size = UDim2.fromOffset(44, 44),
		Position = UDim2.fromOffset(5, 5),
		BackgroundColor3 = Color3.fromRGB(20, 22, 26),
		Stroke = true,
		StrokeColor = UIKit.Theme.Border,
		Corner = false,
		Parent = card,
	})
	if tmpl and tmpl:IsA("Model") then
		local vp = Instance.new("ViewportFrame")
		vp.Name = "Preview"
		vp.Active = false
		vp.BackgroundTransparency = 1
		vp.Size = UDim2.fromScale(1, 1)
		vp.Ambient = Color3.fromRGB(210, 212, 216)
		vp.LightColor = Color3.fromRGB(255, 250, 240)
		vp.LightDirection = Vector3.new(-1, -1.2, -0.7)
		vp.Parent = vpFrame
		local copy = tmpl:Clone()
		copy.Parent = vp
		local cf, size = copy:GetBoundingBox()
		local cam = Instance.new("Camera")
		cam.FieldOfView = 34
		cam.CFrame = CFrame.lookAt(cf.Position + Vector3.new(1, 0.84, 1).Unit * math.max(size.Magnitude * 1.48, 0.015), cf.Position)
		cam.Parent = vp
		vp.CurrentCamera = cam
	end

	UIKit.MakeLabel({
		Text = name,
		Font = UIKit.FontBold,
		TextSize = 11,
		TextColor3 = UIKit.Theme.Text,
		TextWrapped = true,
		Position = UDim2.fromOffset(54, 4),
		Size = UDim2.new(1, -58, 0, if measureMode then 34 else 58),
		Parent = card,
	})

	if measureMode then
		UIKit.MakeButton({
			Name = "Measure_" .. tostring(part.uid),
			Text = "Замер",
			TextSize = 10,
			Size = UDim2.new(1, -58, 0, 20),
			Position = UDim2.new(0, 54, 1, -24),
			BackgroundColor3 = UIKit.Theme.Accent,
			OnClick = onMeasure,
			Parent = card,
		})
	end

	return card
end

return WorkbenchHUD
