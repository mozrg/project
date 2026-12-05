local GuiService = game:GetService("GuiService")
local UserInputService = game:GetService("UserInputService")

local UIKit = require(script.Parent:WaitForChild("UIKit"))

local ThermalCamera = {}

local active = false
local hudFrame: Frame? = nil
local statusLbl: TextLabel? = nil
local peakLbl: TextLabel? = nil
local reticle: Frame? = nil
local spotLbl: TextLabel? = nil
local highlightsByTarget: { [Instance]: Highlight } = {}
local pulseClock = 0

local function clearHighlights()
	for target, hl in pairs(highlightsByTarget) do
		if hl and hl.Parent then
			hl:Destroy()
		end
		highlightsByTarget[target] = nil
	end
	table.clear(highlightsByTarget)
end

local function tempToIronbow(tempC: number): (Color3, number)
	if tempC >= 115 then
		return Color3.fromRGB(255, 248, 150), 0.16
	elseif tempC >= 85 then
		return Color3.fromRGB(255, 132, 36), 0.24
	elseif tempC >= 60 then
		return Color3.fromRGB(224, 64, 118), 0.34
	elseif tempC >= 40 then
		return Color3.fromRGB(88, 96, 232), 0.48
	else
		return Color3.fromRGB(28, 52, 148), 0.62
	end
end

local function ensureHighlight(target: Instance, col: Color3, fillT: number)
	local hl = highlightsByTarget[target]
	if not hl or not hl.Parent then
		hl = Instance.new("Highlight")
		hl.Name = "ThermalHighlight"
		hl.DepthMode = Enum.HighlightDepthMode.AlwaysOnTop
		hl.Adornee = target
		hl.Parent = target
		highlightsByTarget[target] = hl
	end
	hl.FillColor = col
	hl.OutlineColor = col
	hl.FillTransparency = fillT
	hl.OutlineTransparency = math.clamp(fillT - 0.12, 0.05, 0.7)
end

function ThermalCamera.Init(parentGui: Instance)
	if hudFrame and hudFrame.Parent then
		hudFrame:Destroy()
	end
	local frame = Instance.new("Frame")
	frame.Name = "ThermalHUD"
	frame.Size = UDim2.fromScale(1, 1)
	frame.BackgroundColor3 = Color3.fromRGB(16, 12, 36)
	frame.BackgroundTransparency = 0.88
	frame.BorderSizePixel = 0
	frame.Visible = false
	frame.ZIndex = 12
	frame.Active = false
	frame.Parent = parentGui
	hudFrame = frame

	local badge = UIKit.MakeFrame({
		Name = "ThermalTopBadge",
		Size = UDim2.fromOffset(390, 48),
		Position = UDim2.new(0.5, 0, 0, 68),
		AnchorPoint = Vector2.new(0.5, 0),
		BackgroundColor3 = Color3.fromRGB(24, 26, 29),
		BackgroundTransparency = 0.08,
		Stroke = true,
		StrokeColor = Color3.fromRGB(72, 75, 82),
		StrokeThickness = 2,
		Corner = false,
		Padding = 8,
		Parent = frame,
	})
	badge.ZIndex = 13
	statusLbl = UIKit.MakeLabel({
		Text = "FLIR IR-320  E=0.95",
		Size = UDim2.new(1, -110, 0, 16),
		Font = UIKit.FontMono,
		TextSize = 12,
		TextColor3 = UIKit.Theme.Text,
		Parent = badge,
	})
	peakLbl = UIKit.MakeLabel({
		Text = "МАКС: 32°C",
		Size = UDim2.fromOffset(105, 18),
		Position = UDim2.fromScale(1, 0),
		AnchorPoint = Vector2.new(1, 0),
		Font = UIKit.FontMono,
		TextSize = 12,
		TextXAlignment = Enum.TextXAlignment.Right,
		TextColor3 = Color3.fromRGB(230, 157, 53),
		Parent = badge,
	})
	UIKit.MakeLabel({
		Text = "Наведите на плату: КЗ светится жёлтым [T: выкл]",
		Size = UDim2.new(1, 0, 0, 14),
		Position = UDim2.fromOffset(0, 18),
		TextSize = 11,
		TextColor3 = UIKit.Theme.Muted,
		Parent = badge,
	})

	-- Right stepped thermal scale bar (discrete matte bands, zero smooth gradient)
	local scale = UIKit.MakeFrame({
		Name = "ThermalScale",
		Size = UDim2.fromOffset(58, 178),
		Position = UDim2.new(0, 16, 0.42, 0),
		AnchorPoint = Vector2.new(0, 0.5),
		BackgroundColor3 = Color3.fromRGB(24, 26, 29),
		BackgroundTransparency = 0.08,
		Stroke = true,
		StrokeColor = Color3.fromRGB(72, 75, 82),
		StrokeThickness = 2,
		Corner = false,
		Padding = 6,
		Parent = frame,
	})
	scale.ZIndex = 13
	UIKit.MakeLabel({ Text = "140°C", Size = UDim2.new(1, 0, 0, 14), Font = UIKit.FontMono, TextSize = 10, TextXAlignment = Enum.TextXAlignment.Center, TextColor3 = UIKit.Theme.Text, Parent = scale })
	local bar = Instance.new("Frame")
	bar.Size = UDim2.new(0, 16, 1, -34)
	bar.Position = UDim2.fromScale(0.5, 0.5)
	bar.AnchorPoint = Vector2.new(0.5, 0.5)
	bar.BorderSizePixel = 0
	bar.BackgroundTransparency = 1
	bar.Parent = scale
	UIKit.AddStroke(bar, Color3.fromRGB(72, 75, 82), 1, 0)
	local bands = {
		Color3.fromRGB(240, 196, 61),
		Color3.fromRGB(223, 114, 38),
		Color3.fromRGB(186, 59, 52),
		Color3.fromRGB(125, 41, 91),
		Color3.fromRGB(70, 34, 102),
		Color3.fromRGB(33, 22, 58),
	}
	for bIdx, bCol in ipairs(bands) do
		local bFrame = Instance.new("Frame")
		bFrame.BorderSizePixel = 0
		bFrame.BackgroundColor3 = bCol
		bFrame.Size = UDim2.fromScale(1, 1 / #bands)
		bFrame.Position = UDim2.fromScale(0, (bIdx - 1) / #bands)
		bFrame.Parent = bar
	end
	UIKit.MakeLabel({ Text = "25°C", Size = UDim2.new(1, 0, 0, 14), Position = UDim2.fromScale(0, 1), AnchorPoint = Vector2.new(0, 1), Font = UIKit.FontMono, TextSize = 10, TextXAlignment = Enum.TextXAlignment.Center, TextColor3 = UIKit.Theme.Muted, Parent = scale })

	-- Sharp 4-arm crosshair spot-temperature reticle
	local ret = Instance.new("Frame")
	ret.Name = "ThermalReticle"
	ret.Size = UDim2.fromOffset(32, 32)
	ret.AnchorPoint = Vector2.new(0.5, 0.5)
	ret.BackgroundTransparency = 1
	ret.ZIndex = 14
	ret.Active = false
	ret.Parent = frame
	for _, arm in ipairs({
		{ s = UDim2.fromOffset(2, 9), p = UDim2.new(0.5, 0, 0, 0), a = Vector2.new(0.5, 0) },
		{ s = UDim2.fromOffset(2, 9), p = UDim2.new(0.5, 0, 1, 0), a = Vector2.new(0.5, 1) },
		{ s = UDim2.fromOffset(9, 2), p = UDim2.new(0, 0, 0.5, 0), a = Vector2.new(0, 0.5) },
		{ s = UDim2.fromOffset(9, 2), p = UDim2.new(1, 0, 0.5, 0), a = Vector2.new(1, 0.5) },
	}) do
		local af = Instance.new("Frame")
		af.Size = arm.s
		af.Position = arm.p
		af.AnchorPoint = arm.a
		af.BorderSizePixel = 0
		af.BackgroundColor3 = Color3.fromRGB(234, 231, 224)
		af.Parent = ret
	end
	spotLbl = UIKit.MakeLabel({
		Text = "28.4°C",
		Size = UDim2.fromOffset(66, 20),
		Position = UDim2.fromOffset(22, -8),
		Font = UIKit.FontMono,
		TextSize = 12,
		TextColor3 = Color3.fromRGB(234, 231, 224),
		BackgroundColor3 = Color3.fromRGB(24, 26, 29),
		BackgroundTransparency = 0,
		TextXAlignment = Enum.TextXAlignment.Center,
		Parent = ret,
	})
	UIKit.AddStroke(spotLbl, Color3.fromRGB(234, 231, 224), 1, 0)
	reticle = ret
end

function ThermalCamera.SetActive(enabled: boolean)
	active = enabled == true
	if hudFrame then
		hudFrame.Visible = active
	end
	if not active then
		clearHighlights()
	end
end

function ThermalCamera.IsActive(): boolean
	return active
end

function ThermalCamera.Update(dt: number, state: { [string]: any }?, boardFolder: Folder?, cursorWorldPos: Vector3?)
	if not active then
		if next(highlightsByTarget) ~= nil then
			clearHighlights()
		end
		return
	end
	pulseClock += dt
	if hudFrame then
		hudFrame.Visible = true
	end

	local board = state and state.activeBoard
	local ambientC = 27.5
	local spots: { { pos: Vector3, tempC: number } } = {}
	local validTargets: { [Instance]: boolean } = {}
	local maxTemp = ambientC

	if board and boardFolder then
		local powered = board.tested == true or board.isDonor == true or board.repairOrderId ~= nil
		local sockById: { [string]: any } = {}
		for _, s in ipairs(board.sockets or {}) do
			sockById[s.id] = s
		end

		for _, child in ipairs(boardFolder:GetChildren()) do
			if child:IsA("Model") and string.sub(child.Name, 1, 7) == "Placed_" then
				local sid = string.sub(child.Name, 8)
				local s = sockById[sid]
				local tC = ambientC + (if powered then 16 else 4)
				if s and s.placedPart then
					local def = s.placedPart.defect
					if def == "Short" then
						tC = 136 + math.sin(pulseClock * 6) * 4
					elseif def == "Full" then
						tC = 108
					elseif def == "Partial" then
						tC = 79
					elseif s.polarityOk == false then
						tC = 72
					elseif powered then
						tC = 45
					end
				end
				if tC > maxTemp then maxTemp = tC end
				local cf = child:GetBoundingBox()
				table.insert(spots, { pos = cf.Position, tempC = tC })
				local col, fillT = tempToIronbow(tC)
				ensureHighlight(child, col, fillT)
				validTargets[child] = true
			elseif child:IsA("BasePart") and string.sub(child.Name, 1, 4) == "Pad_" then
				local pid = string.sub(child.Name, 5)
				local pState = "Clean"
				for _, pd in ipairs(board.pads or {}) do
					if pd.id == pid then
						pState = pd.state
						break
					end
				end
				if pState == "Bridged" or pState == "Burnt" then
					local tC = if pState == "Bridged" then 124 else 94
					if tC > maxTemp then maxTemp = tC end
					table.insert(spots, { pos = child.Position, tempC = tC })
					local col, fillT = tempToIronbow(tC)
					ensureHighlight(child, col, fillT)
					validTargets[child] = true
				end
			end
		end
	end

	for target, hl in pairs(highlightsByTarget) do
		if not validTargets[target] or not hl.Parent then
			if hl and hl.Parent then hl:Destroy() end
			highlightsByTarget[target] = nil
		end
	end

	if peakLbl then
		peakLbl.Text = string.format("МАКС: %.0f°C", maxTemp)
		peakLbl.TextColor3 = if maxTemp >= 100
			then Color3.fromRGB(254, 240, 138)
			elseif maxTemp >= 65 then Color3.fromRGB(251, 146, 60)
			else Color3.fromRGB(147, 197, 253)
	end
	if statusLbl then
		statusLbl.Text = if maxTemp >= 100
			then "FLIR IR-320  |  ОЧАГ ПЕРЕГРЕВА ОБНАРУЖЕН"
			else "FLIR IR-320  E=0.95"
	end

	if reticle and spotLbl then
		local mouse = UserInputService:GetMouseLocation() - GuiService:GetGuiInset()
		reticle.Position = UDim2.fromOffset(mouse.X, mouse.Y)
		local spotT = ambientC + math.sin(pulseClock * 3.1) * 0.3
		if cursorWorldPos then
			for _, sp in ipairs(spots) do
				local d = (sp.pos - cursorWorldPos).Magnitude
				local contrib = ambientC + (sp.tempC - ambientC) * math.exp(-(d * d) / 0.16)
				if contrib > spotT then
					spotT = contrib
				end
			end
		end
		spotLbl.Text = string.format("%.1f°C", spotT)
		spotLbl.TextColor3 = if spotT >= 95
			then Color3.fromRGB(254, 240, 138)
			elseif spotT >= 60 then Color3.fromRGB(253, 186, 116)
			else Color3.fromRGB(147, 197, 253)
	end
end

return ThermalCamera
