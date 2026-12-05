local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Registry = Shared:WaitForChild("Registry")
local Boards = require(Registry:WaitForChild("Boards"))
local MarketEvents = require(Registry:WaitForChild("MarketEvents"))

local UIKit = require(script.Parent:WaitForChild("UIKit"))
local SoundFX = require(script.Parent:WaitForChild("SoundFX"))

local AdminPanel = {}

local LocalPlayer = Players.LocalPlayer

local adminGui: ScreenGui? = nil
local panelFrame: Frame? = nil
local sidebarBtns: { [string]: TextButton } = {}
local contentScroll: ScrollingFrame? = nil
local targetLbl: TextLabel? = nil

local isAdmin = false
local isOpen = false
local busy = false
local activeTab = "Player" -- "Player" | "Workbench" | "Economy" | "Character" | "Server"
local targetUserId: number? = nil
local overviewData: { [string]: any } = { players = {}, sessionBans = {}, marketEventId = "Stable" }

-- Client-side character cheats (Fly & Noclip)
local flyEnabled = false
local flySpeed = 48
local noclipEnabled = false
local godModeEnabled = false
local walkSpeedPref = 16
local jumpPowerPref = 50

local flyConn: RBXScriptConnection? = nil
local flyAttach: Attachment? = nil
local flyVel: LinearVelocity? = nil
local flyAlign: AlignOrientation? = nil
local noclipConn: RBXScriptConnection? = nil

local sendRequest: ((string, { [string]: any }?) -> { [string]: any })? = nil
local getState: (() -> { [string]: any }?)? = nil
local pushToast: ((string, Color3?) -> ())? = nil
local isStationBusy: (() -> boolean)? = nil

local TABS = {
	{ id = "Player", title = "Игрок и ресурсы" },
	{ id = "Workbench", title = "Верстак и заказы" },
	{ id = "Economy", title = "Экономика и R&D" },
	{ id = "Character", title = "Персонаж" },
	{ id = "Server", title = "Сервер и игроки" },
}

local function makeSectionHeader(parent: Instance, text: string, order: number)
	UIKit.MakeLabel({
		Text = string.upper(text),
		Size = UDim2.new(1, 0, 0, 20),
		Font = UIKit.FontMono,
		TextSize = 11,
		TextColor3 = UIKit.Theme.Amber,
		LayoutOrder = order,
		Parent = parent,
	})
end

local function makeRow(parent: Instance, order: number, gap: number?): Frame
	local f = Instance.new("Frame")
	f.Size = UDim2.new(1, 0, 0, 0)
	f.AutomaticSize = Enum.AutomaticSize.Y
	f.BackgroundTransparency = 1
	f.LayoutOrder = order
	f.Parent = parent
	local l = UIKit.MakeList(f, gap or 6, Enum.FillDirection.Horizontal)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	l.Wraps = true
	return f
end

local function cleanupFlyObjects()
	if flyConn then
		flyConn:Disconnect()
		flyConn = nil
	end
	if flyVel then
		flyVel:Destroy()
		flyVel = nil
	end
	if flyAlign then
		flyAlign:Destroy()
		flyAlign = nil
	end
	if flyAttach then
		flyAttach:Destroy()
		flyAttach = nil
	end
	local char = LocalPlayer and LocalPlayer.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if hum then
		hum.PlatformStand = false
	end
end

local function setFly(enabled: boolean)
	flyEnabled = enabled
	cleanupFlyObjects()
	if not enabled then
		return
	end

	flyConn = RunService.RenderStepped:Connect(function()
		if not flyEnabled then
			return
		end
		local char = LocalPlayer and LocalPlayer.Character
		local root = char and char:FindFirstChild("HumanoidRootPart")
		local hum = char and char:FindFirstChildOfClass("Humanoid")
		if not root or not root:IsA("BasePart") or not hum or hum.Health <= 0 then
			return
		end

		if isStationBusy and isStationBusy() then
			if flyVel then flyVel.VectorVelocity = Vector3.zero end
			hum.PlatformStand = false
			return
		end

		if not flyAttach or flyAttach.Parent ~= root then
			cleanupFlyObjects()
			local att = Instance.new("Attachment")
			att.Name = "AdminFlyAttach"
			att.Parent = root
			flyAttach = att

			local lv = Instance.new("LinearVelocity")
			lv.Name = "AdminFlyVelocity"
			lv.Attachment0 = att
			lv.MaxForce = 1e6
			lv.VectorVelocity = Vector3.zero
			lv.Parent = root
			flyVel = lv

			local ao = Instance.new("AlignOrientation")
			ao.Name = "AdminFlyAlign"
			ao.Mode = Enum.OrientationAlignmentMode.OneAttachment
			ao.Attachment0 = att
			ao.MaxTorque = 1e6
			ao.Responsiveness = 40
			ao.Parent = root
			flyAlign = ao
		end

		hum.PlatformStand = true
		local cam = Workspace.CurrentCamera
		local camCF = if cam then cam.CFrame else root.CFrame
		local dir = Vector3.zero
		if not UserInputService:GetFocusedTextBox() then
			if UserInputService:IsKeyDown(Enum.KeyCode.W) then dir += camCF.LookVector end
			if UserInputService:IsKeyDown(Enum.KeyCode.S) then dir -= camCF.LookVector end
			if UserInputService:IsKeyDown(Enum.KeyCode.D) then dir += camCF.RightVector end
			if UserInputService:IsKeyDown(Enum.KeyCode.A) then dir -= camCF.RightVector end
			if UserInputService:IsKeyDown(Enum.KeyCode.Space) or UserInputService:IsKeyDown(Enum.KeyCode.E) then
				dir += Vector3.new(0, 1, 0)
			end
			if UserInputService:IsKeyDown(Enum.KeyCode.LeftControl) or UserInputService:IsKeyDown(Enum.KeyCode.Q) then
				dir -= Vector3.new(0, 1, 0)
			end
		end
		if dir.Magnitude > 0.01 then
			dir = dir.Unit
		end
		if flyVel then
			flyVel.VectorVelocity = dir * flySpeed
		end
		if flyAlign then
			local lookFlat = Vector3.new(camCF.LookVector.X, 0, camCF.LookVector.Z)
			if lookFlat.Magnitude > 0.01 then
				flyAlign.CFrame = CFrame.lookAt(Vector3.zero, lookFlat.Unit)
			end
		end
	end)
end

local function setNoclip(enabled: boolean)
	noclipEnabled = enabled
	if noclipConn then
		noclipConn:Disconnect()
		noclipConn = nil
	end
	local char = LocalPlayer and LocalPlayer.Character
	if not enabled then
		if char then
			for _, part in ipairs(char:GetDescendants()) do
				if part:IsA("BasePart") then
					local nm = part.Name
					if nm == "HumanoidRootPart" or nm == "UpperTorso" or nm == "LowerTorso" or nm == "Torso" or nm == "Head" then
						part.CanCollide = true
					end
				end
			end
		end
		return
	end
	noclipConn = RunService.Stepped:Connect(function()
		if not noclipEnabled then return end
		if isStationBusy and isStationBusy() then return end
		local c = LocalPlayer and LocalPlayer.Character
		if not c then return end
		for _, part in ipairs(c:GetDescendants()) do
			if part:IsA("BasePart") and part.CanCollide then
				part.CanCollide = false
			end
		end
	end)
end

local renderContent: () -> ()

local function sendAdmin(cmd: string, extraPayload: { [string]: any }?)
	if busy or not sendRequest or not isAdmin then
		return nil
	end
	local p: { [string]: any } = if type(extraPayload) == "table" then table.clone(extraPayload) else {}
	p.cmd = cmd
	if p.targetUserId == nil then
		p.targetUserId = targetUserId or (LocalPlayer and LocalPlayer.UserId)
	end
	busy = true
	local res = sendRequest("AdminCommand", p)
	busy = false
	if res then
		if res.extra and type(res.extra) == "table" then
			overviewData = res.extra
		end
		if cmd ~= "GetAdminData" and res.message and res.message ~= "" and pushToast then
			pushToast("[АДМИН] " .. res.message, if res.ok then UIKit.Theme.Green else UIKit.Theme.Red)
		end
	end
	if isOpen and renderContent then
		renderContent()
	end
	return res
end

local function getTargetInfo(): { [string]: any }
	local tid = targetUserId or (LocalPlayer and LocalPlayer.UserId)
	for _, p in ipairs(overviewData.players or {}) do
		if p.userId == tid then
			return p
		end
	end
	return {
		userId = tid or 0,
		name = LocalPlayer and LocalPlayer.Name or "Вы",
		cash = 0,
		rating = 3.8,
		inMenu = true,
	}
end

renderContent = function()
	if not contentScroll or not panelFrame then
		return
	end
	for id, btn in pairs(sidebarBtns) do
		btn.BackgroundColor3 = if id == activeTab then UIKit.Theme.Primary else UIKit.Theme.Card
	end

	local tgt = getTargetInfo()
	if targetLbl then
		local slotInfo = if tgt.inMenu then "В меню" else string.format("Слот #%s · %s · ★%.2f", tostring(tgt.slotId or "?"), UIKit.FormatMoney(tgt.cash), tgt.rating or 0)
		targetLbl.Text = string.format("Цель: %s  (%s)", tostring(tgt.name), slotInfo)
	end

	UIKit.ClearContent(contentScroll)

	if activeTab == "Player" then
		makeSectionHeader(contentScroll, "Баланс (Деньги)", 1)
		local r1 = makeRow(contentScroll, 2)
		for idx, amt in ipairs({ 100, 1000, 10000, -500 }) do
			UIKit.MakeButton({
				Text = (if amt > 0 then "+" else "") .. UIKit.FormatMoney(amt),
				Size = UDim2.fromOffset(102, 30),
				BackgroundColor3 = if amt > 0 then UIKit.Theme.GreenDark else UIKit.Theme.RedDark,
				LayoutOrder = idx,
				OnClick = function() sendAdmin("AddCash", { amount = amt }) end,
				Parent = r1,
			})
		end

		local rCashCustom = makeRow(contentScroll, 3)
		local cashBox = Instance.new("TextBox")
		cashBox.Size = UDim2.fromOffset(160, 30)
		cashBox.BackgroundColor3 = UIKit.Theme.Bg
		cashBox.TextColor3 = UIKit.Theme.Text
		cashBox.PlaceholderText = "Точная сумма..."
		cashBox.PlaceholderColor3 = UIKit.Theme.Muted
		cashBox.Font = UIKit.FontMono
		cashBox.TextSize = 13
		cashBox.BorderSizePixel = 0
		cashBox.ClearTextOnFocus = false
		cashBox.Text = ""
		cashBox.LayoutOrder = 1
		cashBox.Parent = rCashCustom
		UIKit.AddStroke(cashBox, UIKit.Theme.Border, 1, 0)
		UIKit.AddPadding(cashBox, 8, 2)
		UIKit.MakeButton({
			Text = "Установить $",
			Size = UDim2.fromOffset(132, 30),
			BackgroundColor3 = UIKit.Theme.Accent,
			LayoutOrder = 2,
			OnClick = function()
				local n = tonumber(cashBox.Text)
				if n then sendAdmin("SetCash", { amount = n }) end
			end,
			Parent = rCashCustom,
		})

		makeSectionHeader(contentScroll, "Рейтинг, инструменты и электросеть", 4)
		local r2 = makeRow(contentScroll, 5)
		for idx, rep in ipairs({ 1.0, 3.5, 4.5, 5.0 }) do
			UIKit.MakeButton({
				Text = string.format("%.1f ★", rep),
				Size = UDim2.fromOffset(66, 28),
				BackgroundColor3 = UIKit.Theme.Card,
				LayoutOrder = idx,
				OnClick = function() sendAdmin("SetRating", { rating = rep }) end,
				Parent = r2,
			})
		end
		UIKit.MakeButton({
			Text = "Все инструменты + ИК",
			Size = UDim2.fromOffset(162, 28),
			BackgroundColor3 = UIKit.Theme.Primary,
			LayoutOrder = 5,
			OnClick = function() sendAdmin("UnlockAllTools") end,
			Parent = r2,
		})

		local r3 = makeRow(contentScroll, 6)
		for idx, kw in ipairs({ 8, 16, 30 }) do
			UIKit.MakeButton({
				Text = tostring(kw) .. " кВт",
				Size = UDim2.fromOffset(74, 28),
				BackgroundColor3 = UIKit.Theme.Accent,
				LayoutOrder = idx,
				OnClick = function() sendAdmin("SetPowerKw", { kw = kw }) end,
				Parent = r3,
			})
		end
		UIKit.MakeButton({
			Text = "Обнулить долг аренды",
			Size = UDim2.fromOffset(170, 28),
			BackgroundColor3 = UIKit.Theme.GreenDark,
			LayoutOrder = 4,
			OnClick = function() sendAdmin("ClearRentDebt") end,
			Parent = r3,
		})

		makeSectionHeader(contentScroll, "Выдача комплектов деталей в лоток", 7)
		local r4 = makeRow(contentScroll, 8)
		for idx, bId in ipairs(Boards.Order) do
			local cfg = Boards.List[bId]
			UIKit.MakeButton({
				Text = "+ " .. (cfg and cfg.Name:match("^[^%(]+") or bId),
				Size = UDim2.fromOffset(152, 28),
				BackgroundColor3 = UIKit.Theme.Card,
				TextSize = 11,
				LayoutOrder = idx,
				OnClick = function() sendAdmin("GiveBoardKit", { boardId = bId }) end,
				Parent = r4,
			})
		end
		UIKit.MakeButton({
			Text = "Очистить лоток",
			Size = UDim2.fromOffset(132, 28),
			BackgroundColor3 = UIKit.Theme.RedDark,
			TextSize = 11,
			LayoutOrder = 99,
			OnClick = function() sendAdmin("ClearInventory") end,
			Parent = r4,
		})

	elseif activeTab == "Workbench" then
		makeSectionHeader(contentScroll, "Верстак и пайка", 1)
		local r1 = makeRow(contentScroll, 2)
		UIKit.MakeButton({
			Text = "Авто-собрать и протестировать плату",
			Size = UDim2.fromOffset(265, 34),
			BackgroundColor3 = UIKit.Theme.GreenDark,
			LayoutOrder = 1,
			OnClick = function() sendAdmin("AutoCompleteBoard") end,
			Parent = r1,
		})

		makeSectionHeader(contentScroll, "Заказы, переписки и отзывы", 3)
		local r2 = makeRow(contentScroll, 4)
		UIKit.MakeButton({
			Text = "Пропустить обучение",
			Size = UDim2.fromOffset(162, 30),
			BackgroundColor3 = UIKit.Theme.Accent,
			LayoutOrder = 1,
			OnClick = function() sendAdmin("SkipTutorial") end,
			Parent = r2,
		})
		UIKit.MakeButton({
			Text = "Обновить заказы биржи",
			Size = UDim2.fromOffset(180, 30),
			BackgroundColor3 = UIKit.Theme.Card,
			LayoutOrder = 2,
			OnClick = function() sendAdmin("RegenOrders") end,
			Parent = r2,
		})
		UIKit.MakeButton({
			Text = "Мгновенный ответ NPC",
			Size = UDim2.fromOffset(170, 30),
			BackgroundColor3 = UIKit.Theme.Primary,
			LayoutOrder = 3,
			OnClick = function() sendAdmin("ForceDialogueReplies") end,
			Parent = r2,
		})
		UIKit.MakeButton({
			Text = "+ Плохой отзыв (1★)",
			Size = UDim2.fromOffset(162, 30),
			BackgroundColor3 = UIKit.Theme.Card,
			LayoutOrder = 4,
			OnClick = function() sendAdmin("SpawnBadReview") end,
			Parent = r2,
		})
		UIKit.MakeButton({
			Text = "Сбросить активный заказ",
			Size = UDim2.fromOffset(186, 30),
			BackgroundColor3 = UIKit.Theme.RedDark,
			LayoutOrder = 5,
			OnClick = function() sendAdmin("ClearActiveOrder") end,
			Parent = r2,
		})

	elseif activeTab == "Economy" then
		makeSectionHeader(contentScroll, "Глобальное событие рынка (для всех)", 1)
		local r1 = makeRow(contentScroll, 2)
		local curEv = overviewData.marketEventId
		for idx, evId in ipairs(MarketEvents.Order) do
			local ev = MarketEvents.List[evId]
			UIKit.MakeButton({
				Text = ev and ev.Title or evId,
				Size = UDim2.fromOffset(220, 28),
				BackgroundColor3 = if curEv == evId then UIKit.Theme.Primary else UIKit.Theme.Card,
				TextSize = 11,
				LayoutOrder = idx,
				OnClick = function() sendAdmin("SetMarketEvent", { eventId = evId }) end,
				Parent = r1,
			})
		end

		makeSectionHeader(contentScroll, "R&D, Чертежи и Мировые рынки цели", 3)
		local r2 = makeRow(contentScroll, 4)
		UIKit.MakeButton({
			Text = "Максимум R&D (Gen 5)",
			Size = UDim2.fromOffset(168, 30),
			BackgroundColor3 = UIKit.Theme.GreenDark,
			LayoutOrder = 1,
			OnClick = function() sendAdmin("MaxRD") end,
			Parent = r2,
		})
		UIKit.MakeButton({
			Text = "Выдать все 5 чертежей",
			Size = UDim2.fromOffset(172, 30),
			BackgroundColor3 = UIKit.Theme.Accent,
			LayoutOrder = 2,
			OnClick = function() sendAdmin("UnlockAllBlueprints") end,
			Parent = r2,
		})
		UIKit.MakeButton({
			Text = "Цикл мировых рынков",
			Size = UDim2.fromOffset(168, 30),
			BackgroundColor3 = UIKit.Theme.Primary,
			LayoutOrder = 3,
			OnClick = function() sendAdmin("ForceMarketTick") end,
			Parent = r2,
		})
		UIKit.MakeButton({
			Text = "Обновить тендеры",
			Size = UDim2.fromOffset(152, 30),
			BackgroundColor3 = UIKit.Theme.Card,
			LayoutOrder = 4,
			OnClick = function() sendAdmin("RefreshTenders") end,
			Parent = r2,
		})
		UIKit.MakeButton({
			Text = "Сбросить R&D",
			Size = UDim2.fromOffset(130, 30),
			BackgroundColor3 = UIKit.Theme.RedDark,
			LayoutOrder = 5,
			OnClick = function() sendAdmin("ResetRD") end,
			Parent = r2,
		})

	elseif activeTab == "Character" then
		makeSectionHeader(contentScroll, "Полёт и прохождение сквозь стены (ваш персонаж)", 1)
		local r1 = makeRow(contentScroll, 2)
		UIKit.MakeButton({
			Text = if flyEnabled then "Флай: ВКЛ" else "Флай: ВЫКЛ",
			Size = UDim2.fromOffset(136, 32),
			BackgroundColor3 = if flyEnabled then UIKit.Theme.GreenDark else UIKit.Theme.Card,
			LayoutOrder = 1,
			OnClick = function()
				setFly(not flyEnabled)
				renderContent()
			end,
			Parent = r1,
		})
		for idx, spd in ipairs({ 32, 64, 120 }) do
			UIKit.MakeButton({
				Text = "Скор. " .. tostring(spd),
				Size = UDim2.fromOffset(82, 32),
				BackgroundColor3 = if flySpeed == spd then UIKit.Theme.Accent else UIKit.Theme.Card,
				LayoutOrder = 1 + idx,
				OnClick = function()
					flySpeed = spd
					renderContent()
				end,
				Parent = r1,
			})
		end
		UIKit.MakeButton({
			Text = if noclipEnabled then "Ноуклип: ВКЛ" else "Ноуклип: ВЫКЛ",
			Size = UDim2.fromOffset(146, 32),
			BackgroundColor3 = if noclipEnabled then UIKit.Theme.Primary else UIKit.Theme.Card,
			LayoutOrder = 10,
			OnClick = function()
				setNoclip(not noclipEnabled)
				renderContent()
			end,
			Parent = r1,
		})

		makeSectionHeader(contentScroll, "Параметры персонажа цели (сервер)", 3)
		local r2 = makeRow(contentScroll, 4)
		for idx, ws in ipairs({ 16, 32, 60 }) do
			UIKit.MakeButton({
				Text = "Ходьба " .. tostring(ws),
				Size = UDim2.fromOffset(96, 28),
				BackgroundColor3 = if walkSpeedPref == ws then UIKit.Theme.Accent else UIKit.Theme.Card,
				LayoutOrder = idx,
				OnClick = function()
					walkSpeedPref = ws
					sendAdmin("SetCharacterStats", { walkSpeed = ws })
				end,
				Parent = r2,
			})
		end
		for idx, jp in ipairs({ 50, 100 }) do
			UIKit.MakeButton({
				Text = "Прыжок " .. tostring(jp),
				Size = UDim2.fromOffset(96, 28),
				BackgroundColor3 = if jumpPowerPref == jp then UIKit.Theme.Accent else UIKit.Theme.Card,
				LayoutOrder = 3 + idx,
				OnClick = function()
					jumpPowerPref = jp
					sendAdmin("SetCharacterStats", { jumpPower = jp })
				end,
				Parent = r2,
			})
		end
		UIKit.MakeButton({
			Text = if godModeEnabled then "GodMode: ВКЛ" else "GodMode: ВЫКЛ",
			Size = UDim2.fromOffset(132, 28),
			BackgroundColor3 = if godModeEnabled then UIKit.Theme.GreenDark else UIKit.Theme.Card,
			LayoutOrder = 10,
			OnClick = function()
				godModeEnabled = not godModeEnabled
				sendAdmin("SetCharacterStats", { godMode = godModeEnabled })
			end,
			Parent = r2,
		})

		makeSectionHeader(contentScroll, "Телепорты", 5)
		local r3 = makeRow(contentScroll, 6)
		for idx, tp in ipairs({
			{ mode = "Workshop", label = "В центр гаража" },
			{ mode = "OrderPC", label = "К компьютеру" },
			{ mode = "Workbench", label = "К верстаку" },
			{ mode = "ToTarget", label = "К цели" },
			{ mode = "BringTarget", label = "Призвать цель" },
		}) do
			UIKit.MakeButton({
				Text = tp.label,
				Size = UDim2.fromOffset(124, 28),
				BackgroundColor3 = UIKit.Theme.Card,
				TextSize = 11,
				LayoutOrder = idx,
				OnClick = function() sendAdmin("TeleportTo", { mode = tp.mode }) end,
				Parent = r3,
			})
		end

	elseif activeTab == "Server" then
		makeSectionHeader(contentScroll, "Глобальное объявление на сервер", 1)
		local rAnn = makeRow(contentScroll, 2)
		local annBox = Instance.new("TextBox")
		annBox.Size = UDim2.new(1, -158, 0, 30)
		annBox.BackgroundColor3 = UIKit.Theme.Bg
		annBox.TextColor3 = UIKit.Theme.Text
		annBox.PlaceholderText = "Текст объявления всем игрокам..."
		annBox.PlaceholderColor3 = UIKit.Theme.Muted
		annBox.Font = UIKit.FontSans
		annBox.TextSize = 13
		annBox.BorderSizePixel = 0
		annBox.ClearTextOnFocus = false
		annBox.Text = ""
		annBox.LayoutOrder = 1
		annBox.Parent = rAnn
		UIKit.AddStroke(annBox, UIKit.Theme.Border, 1, 0)
		UIKit.AddPadding(annBox, 8, 2)
		UIKit.MakeButton({
			Text = "Отправить всем",
			Size = UDim2.fromOffset(148, 30),
			BackgroundColor3 = UIKit.Theme.Primary,
			LayoutOrder = 2,
			OnClick = function()
				sendAdmin("BroadcastAnnouncement", { text = annBox.Text })
			end,
			Parent = rAnn,
		})

		makeSectionHeader(contentScroll, "Игроки на сервере (выберите цель)", 3)
		local rRefresh = makeRow(contentScroll, 4)
		UIKit.MakeButton({
			Text = "Обновить список",
			Size = UDim2.fromOffset(146, 26),
			BackgroundColor3 = UIKit.Theme.Accent,
			TextSize = 11,
			LayoutOrder = 1,
			OnClick = function() sendAdmin("GetAdminData") end,
			Parent = rRefresh,
		})
		UIKit.MakeButton({
			Text = "Кикнуть цель",
			Size = UDim2.fromOffset(116, 26),
			BackgroundColor3 = UIKit.Theme.RedDark,
			TextSize = 11,
			LayoutOrder = 2,
			OnClick = function() sendAdmin("KickPlayer") end,
			Parent = rRefresh,
		})
		UIKit.MakeButton({
			Text = "Бан на сессию",
			Size = UDim2.fromOffset(122, 26),
			BackgroundColor3 = UIKit.Theme.Red,
			TextSize = 11,
			LayoutOrder = 3,
			OnClick = function() sendAdmin("SessionBanPlayer") end,
			Parent = rRefresh,
		})
		UIKit.MakeButton({
			Text = "Сбросить слот",
			Size = UDim2.fromOffset(118, 26),
			BackgroundColor3 = UIKit.Theme.Card,
			TextSize = 11,
			LayoutOrder = 4,
			OnClick = function() sendAdmin("ResetTargetSlot") end,
			Parent = rRefresh,
		})

		local orderNum = 10
		local curTid = targetUserId or (LocalPlayer and LocalPlayer.UserId)
		for _, p in ipairs(overviewData.players or {}) do
			orderNum += 1
			local selected = (p.userId == curTid)
			UIKit.MakeButton({
				Text = string.format(
					"%s%s  ·  %s  ·  ★%.2f  %s",
					if selected then "[ЦЕЛЬ] " else "",
					p.name,
					if p.inMenu then "В меню" else UIKit.FormatMoney(p.cash),
					p.rating or 0,
					if p.isAdmin then "[ADMIN]" else ""
				),
				Size = UDim2.new(1, 0, 0, 30),
				BackgroundColor3 = if selected then UIKit.Theme.Accent else UIKit.Theme.Card,
				StrokeColor = if selected then UIKit.Theme.BorderBright else UIKit.Theme.Border,
				TextXAlignment = Enum.TextXAlignment.Left,
				TextSize = 12,
				LayoutOrder = orderNum,
				OnClick = function()
					targetUserId = p.userId
					renderContent()
				end,
				Parent = contentScroll,
			})
		end

		local bans = overviewData.sessionBans or {}
		if #bans > 0 then
			orderNum += 1
			makeSectionHeader(contentScroll, "Забанены на текущей сессии", orderNum)
			for _, b in ipairs(bans) do
				orderNum += 1
				UIKit.MakeButton({
					Text = string.format("Разбанить: %s (%s)", tostring(b.name), tostring(b.reason)),
					Size = UDim2.new(1, 0, 0, 28),
					BackgroundColor3 = UIKit.Theme.PanelAlt,
					TextSize = 11,
					LayoutOrder = orderNum,
					OnClick = function() sendAdmin("UnbanSession", { targetUserId = b.userId }) end,
					Parent = contentScroll,
				})
			end
		end
	end
end

function AdminPanel.Init(playerGui: Instance, reqFn, getFn, toastFn, busyFn)
	sendRequest = reqFn
	getState = getFn
	pushToast = toastFn
	isStationBusy = busyFn

	local gui = Instance.new("ScreenGui")
	gui.Name = "AdminPanelGui"
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 70
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.Enabled = false
	gui.Parent = playerGui
	adminGui = gui

	local frame = UIKit.MakeFrame({
		Name = "AdminWindow",
		Size = UDim2.fromOffset(700, 480),
		Position = UDim2.fromScale(0.5, 0.5),
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundColor3 = UIKit.Theme.Bg,
		Stroke = true,
		StrokeColor = UIKit.Theme.BorderBright,
		StrokeThickness = 2,
		Corner = false,
		ClipsDescendants = true,
		Parent = gui,
	})
	panelFrame = frame

	-- Title Bar
	local hdr = UIKit.MakeFrame({
		Name = "Header",
		Size = UDim2.new(1, 0, 0, 38),
		BackgroundColor3 = UIKit.Theme.Panel,
		Stroke = true,
		StrokeColor = UIKit.Theme.Border,
		Corner = false,
		Padding = 10,
		Parent = frame,
	})
	UIKit.MakeLabel({
		Text = "TECH FOUNDRY · АДМИН-ПАНЕЛЬ [F2]",
		Size = UDim2.new(0.48, 0, 1, 0),
		Font = UIKit.FontBold,
		TextSize = 13,
		TextColor3 = UIKit.Theme.Primary,
		Parent = hdr,
	})
	targetLbl = UIKit.MakeLabel({
		Text = "Цель: —",
		Size = UDim2.new(0.45, -30, 1, 0),
		Position = UDim2.fromScale(0.48, 0),
		Font = UIKit.FontMono,
		TextSize = 11,
		TextColor3 = UIKit.Theme.Muted,
		TextXAlignment = Enum.TextXAlignment.Right,
		TextWrapped = false,
		Parent = hdr,
	})
	targetLbl.TextTruncate = Enum.TextTruncate.AtEnd
	UIKit.MakeButton({
		Text = "×",
		Size = UDim2.fromOffset(26, 24),
		Position = UDim2.fromScale(1, 0.5),
		AnchorPoint = Vector2.new(1, 0.5),
		BackgroundColor3 = UIKit.Theme.RedDark,
		OnClick = function() AdminPanel.SetOpen(false) end,
		Parent = hdr,
	})

	-- Left Sidebar Tabs
	local sidebar = UIKit.MakeFrame({
		Name = "Sidebar",
		Size = UDim2.new(0, 158, 1, -38),
		Position = UDim2.fromOffset(0, 38),
		BackgroundColor3 = UIKit.Theme.Panel,
		Stroke = true,
		StrokeColor = UIKit.Theme.Border,
		Corner = false,
		Padding = 8,
		Parent = frame,
	})
	UIKit.MakeList(sidebar, 6)
	for i, t in ipairs(TABS) do
		local btn = UIKit.MakeButton({
			Name = "AdminTab_" .. t.id,
			Text = t.title,
			Size = UDim2.new(1, 0, 0, 34),
			BackgroundColor3 = UIKit.Theme.Card,
			TextSize = 12,
			LayoutOrder = i,
			OnClick = function()
				activeTab = t.id
				renderContent()
			end,
			Parent = sidebar,
		})
		sidebarBtns[t.id] = btn
	end

	-- Main Content Scroll
	contentScroll = UIKit.MakeScroll({
		Name = "ContentScroll",
		Size = UDim2.new(1, -158, 1, -38),
		Position = UDim2.fromOffset(158, 38),
		Padding = 12,
		ListPadding = 8,
		Parent = frame,
	})

	UserInputService.InputBegan:Connect(function(input, _gp)
		if not isAdmin then
			return
		end
		if UserInputService:GetFocusedTextBox() then
			return
		end
		if input.KeyCode == Enum.KeyCode.F2 then
			SoundFX.Click(1.1)
			AdminPanel.Toggle()
		elseif input.KeyCode == Enum.KeyCode.Escape and isOpen then
			AdminPanel.SetOpen(false)
		end
	end)
end

function AdminPanel.SetAdmin(flag: boolean?)
	isAdmin = (flag == true)
	if not isAdmin then
		if isOpen then AdminPanel.SetOpen(false) end
		if flyEnabled then setFly(false) end
		if noclipEnabled then setNoclip(false) end
	end
end

function AdminPanel.SetOpen(flag: boolean)
	if flag and not isAdmin then
		return
	end
	isOpen = flag
	if adminGui then
		adminGui.Enabled = flag
	end
	if flag then
		renderContent()
		task.spawn(function()
			sendAdmin("GetAdminData")
		end)
	end
end

function AdminPanel.Toggle()
	AdminPanel.SetOpen(not isOpen)
end

function AdminPanel.SetTab(tabId: string)
	activeTab = tabId
	if isOpen then
		renderContent()
	end
end

function AdminPanel.IsOpen(): boolean
	return isOpen
end

function AdminPanel.GetDebugState(): { [string]: any }
	return {
		isAdmin = isAdmin,
		isOpen = isOpen,
		activeTab = activeTab,
		flyEnabled = flyEnabled,
		noclipEnabled = noclipEnabled,
	}
end

return AdminPanel
