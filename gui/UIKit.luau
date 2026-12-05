local TweenService = game:GetService("TweenService")

local SoundFX = require(script.Parent:WaitForChild("SoundFX"))

local UIKit = {}

UIKit.Theme = {
	Bg = Color3.fromRGB(28, 29, 32),
	Panel = Color3.fromRGB(32, 34, 38),
	PanelAlt = Color3.fromRGB(40, 42, 46),
	Card = Color3.fromRGB(37, 39, 43),
	CardHover = Color3.fromRGB(48, 51, 56),
	Border = Color3.fromRGB(60, 63, 69),
	BorderBright = Color3.fromRGB(92, 96, 104),
	Text = Color3.fromRGB(236, 233, 226),
	Muted = Color3.fromRGB(154, 152, 145),
	Accent = Color3.fromRGB(43, 91, 132),
	AccentHover = Color3.fromRGB(58, 112, 160),
	Primary = Color3.fromRGB(200, 75, 49),
	PrimaryHover = Color3.fromRGB(220, 90, 62),
	Green = Color3.fromRGB(84, 180, 120),
	GreenDark = Color3.fromRGB(45, 122, 77),
	Amber = Color3.fromRGB(217, 155, 56),
	Red = Color3.fromRGB(196, 62, 52),
	RedDark = Color3.fromRGB(145, 44, 36),
	Purple = Color3.fromRGB(78, 86, 98),
	Cyan = Color3.fromRGB(95, 168, 211),
	Paper = Color3.fromRGB(237, 234, 228),
	PaperAlt = Color3.fromRGB(226, 221, 212),
	Chrome = Color3.fromRGB(216, 212, 204),
	Ink = Color3.fromRGB(28, 29, 32),
	InkMuted = Color3.fromRGB(88, 84, 77),
	BorderPaper = Color3.fromRGB(165, 160, 150),
}

UIKit.FontSans = Enum.Font.SourceSansSemibold
UIKit.FontBold = Enum.Font.SourceSansBold
UIKit.FontMono = Enum.Font.Code

function UIKit.AddCorner(_inst: Instance, _px: number?): UICorner?
	return nil
end

function UIKit.AddStroke(inst: Instance, color: Color3?, thickness: number?, transparency: number?): UIStroke
	local s = Instance.new("UIStroke")
	s.Color = color or UIKit.Theme.Border
	s.Thickness = thickness or 1
	s.Transparency = transparency or 0
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = inst
	return s
end

function UIKit.AddPadding(inst: Instance, padX: number?, padY: number?): UIPadding
	local p = Instance.new("UIPadding")
	local x = padX or 10
	local y = padY or x
	p.PaddingLeft = UDim.new(0, x)
	p.PaddingRight = UDim.new(0, x)
	p.PaddingTop = UDim.new(0, y)
	p.PaddingBottom = UDim.new(0, y)
	p.Parent = inst
	return p
end

function UIKit.AddGradient(_inst: Instance, _topColor: Color3?, _bottomColor: Color3?, _rotation: number?): UIGradient?
	return nil
end

function UIKit.AddAccentBar(_inst: Instance, _color: Color3, _side: string?, _thickness: number?): Frame?
	return nil
end

function UIKit.MakeList(parent: Instance, padding: number?, direction: Enum.FillDirection?): UIListLayout
	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, padding or 8)
	layout.FillDirection = direction or Enum.FillDirection.Vertical
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = parent
	return layout
end

function UIKit.MakeFrame(props: { [string]: any }): Frame
	local f = Instance.new("Frame")
	f.Name = props.Name or "Frame"
	f.Size = props.Size or UDim2.fromScale(1, 1)
	f.Position = props.Position or UDim2.new()
	f.AnchorPoint = props.AnchorPoint or Vector2.zero
	f.BackgroundColor3 = props.BackgroundColor3 or UIKit.Theme.Panel
	f.BackgroundTransparency = if props.BackgroundTransparency ~= nil then props.BackgroundTransparency else 0
	f.BorderSizePixel = 0
	if props.LayoutOrder then
		f.LayoutOrder = props.LayoutOrder
	end
	if props.ZIndex then
		f.ZIndex = props.ZIndex
	end
	if props.Visible ~= nil then
		f.Visible = props.Visible
	end
	if props.ClipsDescendants ~= nil then
		f.ClipsDescendants = props.ClipsDescendants
	end
	if props.AutomaticSize then
		f.AutomaticSize = props.AutomaticSize
	end
	if props.Corner ~= false then
		-- 0px sharp architectural corners across all simulator frames
	end
	if props.Stroke then
		UIKit.AddStroke(f, props.StrokeColor or UIKit.Theme.Border, props.StrokeThickness or 1, props.StrokeTransparency or 0)
	end
	if props.Padding then
		UIKit.AddPadding(f, props.Padding, props.PaddingY)
	end
	if props.Parent then
		f.Parent = props.Parent
	end
	return f
end

function UIKit.MakeLabel(props: { [string]: any }): TextLabel
	local lbl = Instance.new("TextLabel")
	lbl.Name = props.Name or "Label"
	lbl.Size = props.Size or UDim2.fromScale(1, 0)
	lbl.Position = props.Position or UDim2.new()
	lbl.AnchorPoint = props.AnchorPoint or Vector2.zero
	lbl.BackgroundTransparency = if props.BackgroundTransparency ~= nil then props.BackgroundTransparency else 1
	if props.BackgroundColor3 then
		lbl.BackgroundColor3 = props.BackgroundColor3
	end
	lbl.BorderSizePixel = 0
	lbl.Text = props.Text or ""
	lbl.TextColor3 = props.TextColor3 or UIKit.Theme.Text
	lbl.TextSize = props.TextSize or 14
	lbl.Font = props.Font or UIKit.FontSans
	lbl.TextXAlignment = props.TextXAlignment or Enum.TextXAlignment.Left
	lbl.TextYAlignment = props.TextYAlignment or Enum.TextYAlignment.Center
	lbl.TextWrapped = if props.TextWrapped ~= nil then props.TextWrapped else true
	if props.RichText ~= nil then
		lbl.RichText = props.RichText
	end
	if props.AutomaticSize then
		lbl.AutomaticSize = props.AutomaticSize
	end
	if props.LayoutOrder then
		lbl.LayoutOrder = props.LayoutOrder
	end
	if props.ZIndex then
		lbl.ZIndex = props.ZIndex
	end
	if props.Visible ~= nil then
		lbl.Visible = props.Visible
	end
	if props.Parent then
		lbl.Parent = props.Parent
	end
	return lbl
end

function UIKit.MakeButton(props: { [string]: any }): TextButton
	local btn = Instance.new("TextButton")
	btn.Name = props.Name or "Button"
	btn.Size = props.Size or UDim2.fromOffset(120, 34)
	btn.Position = props.Position or UDim2.new()
	btn.AnchorPoint = props.AnchorPoint or Vector2.zero
	local baseColor = props.BackgroundColor3 or UIKit.Theme.Card
	btn.BackgroundColor3 = baseColor
	btn.BackgroundTransparency = if props.BackgroundTransparency ~= nil then props.BackgroundTransparency else 0
	btn.BorderSizePixel = 0
	btn.AutoButtonColor = false
	btn.Text = props.Text or "Button"
	btn.TextColor3 = props.TextColor3 or UIKit.Theme.Text
	btn.TextSize = props.TextSize or 13
	btn.Font = props.Font or UIKit.FontBold
	btn.TextWrapped = if props.TextWrapped ~= nil then props.TextWrapped else false
	if props.LayoutOrder then
		btn.LayoutOrder = props.LayoutOrder
	end
	if props.ZIndex then
		btn.ZIndex = props.ZIndex
	end
	if props.Visible ~= nil then
		btn.Visible = props.Visible
	end
	local stroke = nil
	if props.Stroke ~= false then
		stroke = UIKit.AddStroke(btn, props.StrokeColor or UIKit.Theme.Border, props.StrokeThickness or 1, if props.StrokeTransparency ~= nil then props.StrokeTransparency else 0)
	end

	local disabled = props.Disabled == true
	if disabled then
		btn.BackgroundTransparency = 0.45
		btn.TextTransparency = 0.45
	end

	local hoverColor = props.HoverColor or Color3.new(
		math.min(1, baseColor.R + 0.06),
		math.min(1, baseColor.G + 0.06),
		math.min(1, baseColor.B + 0.06)
	)
	local tweenInfo = TweenInfo.new(0.08, Enum.EasingStyle.Linear, Enum.EasingDirection.Out)
	local baseStrokeCol = if stroke then stroke.Color else UIKit.Theme.Border

	btn.MouseEnter:Connect(function()
		if not disabled then
			TweenService:Create(btn, tweenInfo, { BackgroundColor3 = hoverColor }):Play()
			if stroke then
				TweenService:Create(stroke, tweenInfo, { Color = UIKit.Theme.BorderBright }):Play()
			end
		end
	end)
	btn.MouseLeave:Connect(function()
		TweenService:Create(btn, tweenInfo, { BackgroundColor3 = baseColor }):Play()
		if stroke then
			TweenService:Create(stroke, tweenInfo, { Color = baseStrokeCol }):Play()
		end
	end)
	btn.Activated:Connect(function()
		if disabled then
			return
		end
		if props.Silent ~= true then
			SoundFX.Click()
		end
		if props.OnClick then
			props.OnClick()
		end
	end)

	if props.Parent then
		btn.Parent = props.Parent
	end
	return btn
end

function UIKit.MakeScroll(props: { [string]: any }): ScrollingFrame
	local sf = Instance.new("ScrollingFrame")
	sf.Name = props.Name or "Scroll"
	sf.Size = props.Size or UDim2.fromScale(1, 1)
	sf.Position = props.Position or UDim2.new()
	sf.AnchorPoint = props.AnchorPoint or Vector2.zero
	sf.BackgroundTransparency = if props.BackgroundTransparency ~= nil then props.BackgroundTransparency else 1
	sf.BorderSizePixel = 0
	sf.CanvasSize = UDim2.new(0, 0, 0, 0)
	sf.AutomaticCanvasSize = Enum.AutomaticSize.Y
	sf.ScrollBarThickness = props.ScrollBarThickness or 6
	sf.ScrollBarImageColor3 = UIKit.Theme.Border
	sf.ScrollingDirection = Enum.ScrollingDirection.Y
	if props.Padding then
		UIKit.AddPadding(sf, props.Padding, props.Padding)
	end
	UIKit.MakeList(sf, props.ListPadding or 8)
	if props.Parent then
		sf.Parent = props.Parent
	end
	return sf
end

function UIKit.MakeBadge(parent: Instance, text: string, bg: Color3?, fg: Color3?, layoutOrder: number?): TextLabel
	local lbl = UIKit.MakeLabel({
		Name = "Badge",
		Size = UDim2.fromOffset(0, 22),
		AutomaticSize = Enum.AutomaticSize.X,
		BackgroundTransparency = 0,
		BackgroundColor3 = bg or UIKit.Theme.Card,
		Text = text,
		TextColor3 = fg or UIKit.Theme.Text,
		TextSize = 11,
		Font = UIKit.FontBold,
		TextXAlignment = Enum.TextXAlignment.Center,
		TextWrapped = false,
		LayoutOrder = layoutOrder,
		Parent = parent,
	})
	UIKit.AddStroke(lbl, UIKit.Theme.Border, 1, 0)
	UIKit.AddPadding(lbl, 8, 2)
	return lbl
end

function UIKit.ClearContent(container: Instance)
	for _, child in ipairs(container:GetChildren()) do
		if not child:IsA("UILayout") and not child:IsA("UIPadding") and not child:IsA("UICorner") and not child:IsA("UIStroke") and not child:IsA("UIScale") and not child:IsA("UIGradient") then
			child:Destroy()
		end
	end
end

function UIKit.TweenOpen(frame: GuiObject)
	frame.Visible = true
end

function UIKit.TweenClose(frame: GuiObject, onDone: (() -> ())?)
	frame.Visible = false
	if onDone then
		onDone()
	end
end

function UIKit.FormatMoney(amount: number?): string
	local v = math.round(amount or 0)
	local sign = if v < 0 then "-" else ""
	local absStr = tostring(math.abs(v))
	local formatted = absStr:reverse():gsub("(%d%d%d)", "%1 "):reverse():gsub("^ ", "")
	return sign .. "$" .. formatted
end

return UIKit
