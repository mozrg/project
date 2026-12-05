local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local UIKit = require(script.Parent.UIKit)
local FirstOrderGuide = {}
FirstOrderGuide.__index = FirstOrderGuide

local function matchingDeviceReady(state, boardId)
	local board = state.activeBoard
	local order = state.activeOrder
	if order and order.kind=="Repair" then return board and board.repairOrderId==order.id and board.tested and board.quality~="Poor" or false end
	if board and board.boardId == boardId and board.tested and board.quality ~= "Poor" and board.cased then return true end
	for _, item in ipairs(state.finishedDevices or {}) do
		if item.boardId == boardId and item.quality ~= "Poor" then return true end
	end
	return false
end

FirstOrderGuide.IsReady = matchingDeviceReady

local function getStep(state, atBench)
	local order = state.activeOrder
	if not order then
		return 1, "Сядьте за рабочий компьютер", "Ваша первая работа — собрать повербанк для Артёма. Сначала найдите его заявку на компьютере.", "Открыть компьютер", "Desktop"
	end
	if matchingDeviceReady(state, order.boardId) then
		return 6, "Повербанк готов к выдаче", "Сдайте устройство Артёму, чтобы получить оплату.", "Сдать заказ", "Deliver"
	end
	if not atBench then
		return 2, "Перейдите к верстаку", "Откройте верстак. Начните с печатной платы из лотка.", "Открыть верстак", "WorkbenchStation"
	end
	local board = state.activeBoard
	if not board then
		return 2, "Установите плату", "Нажмите «Положить PCB», затем выберите место на синем коврике. PCB — это печатная плата."
	end
	if board.boardId ~= order.boardId then
		return 2, "Поставьте плату повербанка", "На коврике другая плата. Освободите коврик, чтобы продолжить заказ."
	end
	local placed = 0
	for _, slot in ipairs(board.sockets or {}) do
		if slot.placedPart and slot.polarityOk == false then
			return 3, "Исправьте полярность", "Снимите деталь, поверните кнопкой «Повернуть» и сверяйтесь с маркировкой «+» на слоте."
		elseif slot.placedPart then
			placed += 1
		end
	end
	local slots = #(board.sockets or {})
	if placed < slots then
		return 3, string.format("Установите детали · %d/%d", placed, slots), "Возьмите деталь из лотка и выберите подходящее место. Следите за подсказкой о полярности."
	end
	local joined = 0
	for _, pad in ipairs(board.pads or {}) do
		if pad.state == "Bridged" or pad.state == "Burnt" then
			return 4, "Очистите контакт " .. pad.label, "Выберите «Оплётка», нажмите на контакт, затем пропаяйте его снова."
		elseif pad.state == "Clean" or pad.state == "Cold" then
			joined += 1
		end
	end
	if board.tested and board.quality == "Poor" then
		return 4, "Проверьте контакты и детали", "Холодную пайку можно прогреть заново. Проверьте подозрительные детали мультиметром."
	end
	local pads = #(board.pads or {})
	if board.tested and board.quality ~= "Poor" then
		if not board.caseInstalled then
			return 5, "Установите корпус", "Возьмите «Корпус PB» в лотке (или нажмите «Надеть корпус»)."
		end
		return 5, "Закрутите 4 винта", "Отвёрткой [6] затяните все 4 угловых винта на корпусе."
	end
	if joined < pads then
		return 4, string.format("Пропаяйте контакты · %d/%d", joined, pads), "Выберите «Паяльник», удерживайте на контакте и отпустите в фазе «РАСПЛАВ · СМАЧИВАНИЕ»."
	end
	return 5, "Проверьте устройство", "Нажмите «7 Тест ЛБП», чтобы проверить питание платы. После успешного теста понадобится корпус."
end

function FirstOrderGuide.new(parent, goTo, skip, benchCue)
	local self = setmetatable({}, FirstOrderGuide)
	self.benchCue = benchCue
	local panel = UIKit.MakeFrame({
		Name = "FirstOrderGuide", Position = UDim2.fromOffset(14, 62),
		Size = UDim2.new(0.9, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y,
		BackgroundColor3 = UIKit.Theme.Bg, BackgroundTransparency = 0,
		Corner = false, Stroke = true, StrokeColor = UIKit.Theme.BorderBright, StrokeThickness = 2, Padding = 12,
		Visible = false, ZIndex = 18, Parent = parent,
	})
	local size = Instance.new("UISizeConstraint")
	size.MaxSize = Vector2.new(326, 320)
	size.Parent = panel
	UIKit.MakeList(panel, 6)
	self.panel = panel

	local header = UIKit.MakeFrame({
		Size = UDim2.new(1, 0, 0, 16), BackgroundTransparency = 1, LayoutOrder = 1, Parent = panel,
	})
	self.header = header
	self.eyebrow = UIKit.MakeLabel({
		Text = "Первый заказ", Font = UIKit.FontMono, TextSize = 12,
		TextColor3 = UIKit.Theme.Amber, Size = UDim2.new(0.7, 0, 1, 0), Parent = header,
	})
	self.counter = UIKit.MakeLabel({
		Text = "", Font = UIKit.FontMono, TextSize = 12, TextColor3 = UIKit.Theme.Muted,
		Size = UDim2.new(0.3, 0, 1, 0), Position = UDim2.fromScale(0.7, 0),
		TextXAlignment = Enum.TextXAlignment.Right, Parent = header,
	})
	self.title = UIKit.MakeLabel({
		Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y,
		TextSize = 18, Font = UIKit.FontBold, LayoutOrder = 2, Parent = panel,
	})
	self.detail = UIKit.MakeLabel({
		Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y,
		TextColor3 = UIKit.Theme.Muted, TextSize = 15, LayoutOrder = 3, Parent = panel,
	})
	local track = UIKit.MakeFrame({
		Size = UDim2.new(1, 0, 0, 3), BackgroundColor3 = UIKit.Theme.Border,
		Corner = 2, LayoutOrder = 4, Parent = panel,
	})
	self.fill = UIKit.MakeFrame({
		Size = UDim2.fromScale(0, 1), BackgroundColor3 = UIKit.Theme.Amber, Corner = 2, Parent = track,
	})
	self.actions = UIKit.MakeFrame({
		Size = UDim2.new(1, 0, 0, 34), BackgroundTransparency = 1, LayoutOrder = 5, Parent = panel,
	})
	self.go = UIKit.MakeButton({
		Name = "GoToFirstOrderTask", Size = UDim2.new(0.63, -3, 1, 0),
		BackgroundColor3 = UIKit.Theme.Primary, Parent = self.actions,
		OnClick = function() if self.helpAvailable then self.helpBoard = self.currentPlaced elseif self.destination then goTo(self.destination) end end,
	})
	self.skip = UIKit.MakeButton({
		Name = "SkipFirstOrderGuide", Text = "Пропустить", TextSize = 11, Size = UDim2.new(0.37, 0, 1, 0),
		Position = UDim2.fromScale(0.63, 0), BackgroundColor3 = UIKit.Theme.PanelAlt, Parent = self.actions,
		OnClick = function()
			if self.confirmSkip then
				self.confirmSkip = false
				self.skip.Text = "Пропустить"
				skip()
			else
				self.confirmSkip = true
				self.skip.Text = "Подтвердить"
			end
		end,
	})

	local outline = Instance.new("Highlight")
	outline.Name = "FirstOrderStation"
	outline.FillTransparency = 0.76
	outline.OutlineTransparency = 0
	outline.OutlineColor = UIKit.Theme.Amber
	outline.FillColor = UIKit.Theme.Amber
	outline.DepthMode = Enum.HighlightDepthMode.Occluded
	outline.Enabled = false
	outline.Parent = parent
	self.outline = outline
	return self
end

function FirstOrderGuide:Update(state, atBench, atPC)
	if not state then
		self.panel.Visible = false
		self.outline.Enabled = false
		self.wasActive = false
		self.lastStep = nil
		self.showNextOrder = false
		return
	end

	local repair = not state.repairLessonDone and state.activeOrder and state.activeOrder.kind=="Repair"
	local active = state.firstOrder == "active"
	if not active and self.wasActive and state.firstOrder == "completed" then
		self.showNextOrder = false
	end
	self.wasActive = active
	if active or state.activeOrder or state.firstOrder ~= "completed" then self.showNextOrder = false end
	local showComplete = self.showNextOrder
	local viewport = self.panel.Parent.AbsoluteSize
	local stacked = viewport.X < 980
	local compact = atBench and viewport.Y < 430
	self.header.Visible = true
	self.detail.Visible = true
	self.panel.Position = UDim2.fromOffset(14, if stacked then 106 else 62)
	self.panel.Visible = not atPC and (active or repair==true or showComplete == true)
	self.outline.Enabled = false
	if not self.panel.Visible then return end

	local step, title, detail, action, destination
	if repair then
		local board=state.activeBoard
		if matchingDeviceReady(state,state.activeOrder.boardId) then
			step,title,detail,action,destination=5,"Ремонт проверен","Передайте рабочее устройство клиенту.","Сдать ремонт","Deliver"
		elseif not atBench or not board then
			step,title,detail,action,destination=1,"Осмотрите устройство клиента",state.activeOrder.symptom or "Плата клиента ждёт на верстаке.","К верстаку","WorkbenchStation"
		else
			local mode, targetId
			title,detail,mode,targetId,step=require(script.Parent.RepairBenchGuide).step(board,state.inventory or {},nil)
			if mode=="Shop" then action,destination="В магазин","Shop" end
		end
	elseif active then
		step, title, detail, action, destination = getStep(state, atBench)
	else
		step, title, detail, action, destination = 7, "Артём получил повербанк", "Оплата получена. Выберите следующую работу на бирже заказов.", "Выбрать следующий заказ", "OrderPC"
	end

	self.helpAvailable = false
	if (active or repair) and atBench and self.benchCue then
		local cueTitle, cueDetail = self.benchCue(state,true)
		if cueTitle then title, detail = cueTitle, cueDetail end
	end
	local phases = {"Заказ клиента","Подготовка","Сборка","Пайка","Проверка и корпус","Выдача"}
	self.eyebrow.Text = if repair then "Ремонт · "..({"Приёмка","Диагностика","Восстановление","Проверка","Выдача"})[step] else phases[step] or "Заказ закрыт"
	self.title.Text = title
	self.detail.Text = detail
	self.eyebrow.TextColor3 = if active or repair then UIKit.Theme.Amber else UIKit.Theme.Green
	self.fill.BackgroundColor3 = self.eyebrow.TextColor3
	self.counter.Text = if repair then string.format("%d / 5",step) elseif active then string.format("%d / 6", step) else "Готово"
	self.destination = destination
	self.actions.Visible = action ~= nil
	self.skip.Visible = active and step < 6
	self.go.Size = if self.skip.Visible then UDim2.new(0.63,-3,1,0) else UDim2.fromScale(1,1)
	if self.helpAvailable then self.go.Text = "Показать деталь" end
	-- The compact view leaves the tray and work area clear when the player is seated.
	if action then self.go.Text = action end
	if self.lastStep ~= step then
		self.lastStep = step
		self.confirmSkip = false
		self.skip.Text = "Пропустить"
		TweenService:Create(self.fill, TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			Size = UDim2.fromScale(math.min(1, step / (if repair then 5 else 6)), 1),
		}):Play()
	end
	local workshop = require(script.Parent.WorkshopContext).Get()
	local target = workshop and destination and workshop:FindFirstChild(if destination == "Desktop" then "OrderPC" else destination)
	if active and target and not atBench then
		self.outline.Adornee = target
		self.outline.Enabled = true
	end
end

return FirstOrderGuide
