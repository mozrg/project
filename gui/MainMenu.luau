local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Difficulties = require(Shared:WaitForChild("Registry"):WaitForChild("Difficulties"))

local UIKit = require(script.Parent:WaitForChild("UIKit"))
local SoundFX = require(script.Parent:WaitForChild("SoundFX"))
local GameSettings = require(script.Parent:WaitForChild("GameSettings"))

local MainMenu = {}

local menuGui: ScreenGui? = nil
local panelRoot: Frame? = nil
local contentFrame: ScrollingFrame? = nil
local statusFooter: TextLabel? = nil
local saveInfoStrip: Frame? = nil

local isOpen = false
local busy = false
local currentScreen = "Title" -- "Title" | "Slots" | "Settings" | "Difficulty" | "CustomDifficulty"
local pendingSlotId = 1
local confirmDeleteSlot: number? = nil
local customOpts = {
	startCash = 300,
	rentEnabled = true,
	partBreakage = true,
	marketDynamic = "Real",
	repDecay = "Balanced",
	defectLevel = "Normal",
}
local menuSummary: { [string]: any }? = nil
local savedFov = 70
local renderConn: RBXScriptConnection? = nil
local menuAngle = 0

local sendRequest: ((string, { [string]: any }?) -> { [string]: any })? = nil
local onEnteredGame: (({ [string]: any }) -> ())? = nil
local pushToast: ((string, Color3?) -> ())? = nil

local function lockCharacter(locked: boolean)
	local plr = Players.LocalPlayer
	local char = plr and plr.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if hum then
		if locked then
			hum.WalkSpeed = 0
			hum.JumpPower = 0
		else
			hum.WalkSpeed = 16
			hum.JumpPower = 50
		end
	end
end

local function updateCameraLoop(dt: number)
	if not isOpen then
		return
	end
	lockCharacter(true)
	local ws = Workspace:FindFirstChild("Workshop")
	local camPos = ws and ws:FindFirstChild("MenuCamPos")
	local camFocus = ws and ws:FindFirstChild("MenuCamFocus")
	local cam = Workspace.CurrentCamera
	if cam and camPos and camFocus and camPos:IsA("BasePart") and camFocus:IsA("BasePart") then
		menuAngle += dt * 0.28
		local sway = Vector3.new(math.sin(menuAngle) * 1.1, math.cos(menuAngle * 0.7) * 0.25, math.cos(menuAngle) * 0.55)
		cam.CameraType = Enum.CameraType.Scriptable
		cam.CFrame = CFrame.lookAt(camPos.Position + sway, camFocus.Position)
	end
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

local function renderScreen()
	if not contentFrame then
		return
	end
	UIKit.ClearContent(contentFrame)

	if statusFooter then
		local status = menuSummary and menuSummary.dataStoreStatus or "loading"
		local labels = {
			loading = "Загрузка сохранений...",
			unavailable = "Облако недоступно",
			conflict = "Слот изменился в другой сессии",
			save_error = "Есть несохранённые изменения",
			session = "Тест Studio · до остановки",
			studio = "Studio · тестовые слоты",
			ready = "Облачное автосохранение",
		}
		statusFooter.Text = labels[status] or labels.loading
		statusFooter.TextColor3 = if status == "unavailable" or status == "save_error" or status == "conflict"
			then UIKit.Theme.Amber else UIKit.Theme.Muted
	end

	if saveInfoStrip then
		UIKit.ClearContent(saveInfoStrip)
		local firstOccupied = nil
		if currentScreen == "Title" and menuSummary and menuSummary.slotsReady and type(menuSummary.slots) == "table" then
			for _, sl in ipairs(menuSummary.slots) do
				if sl.occupied then
					firstOccupied = sl
					break
				end
			end
		end
		saveInfoStrip.Visible = (firstOccupied ~= nil)
		if firstOccupied then
			local cells = {
				{ k = "СЛОТ " .. tostring(firstOccupied.slotId), v = firstOccupied.garageName or ("Бокс #" .. tostring(firstOccupied.slotId)), col = UIKit.Theme.Text, font = UIKit.FontBold },
				{ k = "БАЛАНС", v = UIKit.FormatMoney(firstOccupied.cash), col = UIKit.Theme.Green, font = UIKit.FontMono },
				{ k = "РЕЙТИНГ", v = string.format("%.1f ★", firstOccupied.rating or 0), col = UIKit.Theme.Amber, font = UIKit.FontMono },
				{ k = "ЗАКАЗЫ", v = tostring(firstOccupied.completedOrders or 0), col = UIKit.Theme.Text, font = UIKit.FontMono },
			}
			for cIdx, cData in ipairs(cells) do
				local cell = UIKit.MakeFrame({
					Name = "Cell_" .. tostring(cIdx),
					Size = UDim2.fromOffset(0, 44),
					AutomaticSize = Enum.AutomaticSize.X,
					BackgroundTransparency = 1,
					Corner = false,
					Padding = 12,
					PaddingY = 4,
					LayoutOrder = cIdx * 2 - 1,
					Parent = saveInfoStrip,
				})
				UIKit.MakeLabel({ Text = cData.k, Size = UDim2.fromOffset(0, 14), AutomaticSize = Enum.AutomaticSize.X, TextSize = 11, Font = UIKit.FontMono, TextColor3 = UIKit.Theme.Muted, TextWrapped = false, Parent = cell })
				UIKit.MakeLabel({ Text = cData.v, Size = UDim2.fromOffset(0, 22), AutomaticSize = Enum.AutomaticSize.X, Position = UDim2.fromOffset(0, 16), TextSize = 15, Font = cData.font, TextColor3 = cData.col, TextWrapped = false, Parent = cell })
				if cIdx < #cells then
					UIKit.MakeFrame({ Size = UDim2.fromOffset(1, 36), BackgroundColor3 = UIKit.Theme.Border, Corner = false, LayoutOrder = cIdx * 2, Parent = saveInfoStrip })
				end
			end
		end
	end

	if currentScreen == "Title" then
		UIKit.MakeLabel({
			Text = "ВЕРСИЯ 0.9",
			Size = UDim2.fromOffset(92, 22),
			BackgroundTransparency = 0,
			BackgroundColor3 = UIKit.Theme.Primary,
			TextColor3 = UIKit.Theme.Text,
			TextSize = 12,
			Font = UIKit.FontMono,
			TextXAlignment = Enum.TextXAlignment.Center,
			LayoutOrder = 1,
			Parent = contentFrame,
		})
		UIKit.MakeLabel({
			Text = "TECH FOUNDRY",
			Size = UDim2.new(1, 0, 0, 38),
			TextSize = 36,
			Font = UIKit.FontBold,
			LayoutOrder = 2,
			Parent = contentFrame,
		})
		UIKit.MakeLabel({
			Text = "ЗАВОД ОБОРУДОВАНИЯ",
			Size = UDim2.new(1, 0, 0, 18),
			TextSize = 13,
			Font = UIKit.FontBold,
			TextColor3 = UIKit.Theme.Muted,
			LayoutOrder = 3,
			Parent = contentFrame,
		})
		UIKit.MakeFrame({
			Size = UDim2.new(1, 0, 0, 1),
			BackgroundColor3 = UIKit.Theme.Border,
			Corner = false,
			LayoutOrder = 4,
			Parent = contentFrame,
		})
		UIKit.MakeLabel({
			Text = "Откройте мастерскую, примите заказ на ПК и соберите первое устройство на верстаке.",
			Size = UDim2.new(1, 0, 0, 0),
			AutomaticSize = Enum.AutomaticSize.Y,
			TextColor3 = UIKit.Theme.Muted,
			TextSize = 14,
			LayoutOrder = 5,
			Parent = contentFrame,
		})

		local spacer = UIKit.MakeFrame({
			Size = UDim2.new(1, 0, 0, 14),
			BackgroundTransparency = 1,
			Corner = false,
			LayoutOrder = 6,
			Parent = contentFrame,
		})

		local firstOccupied = nil
		if menuSummary and menuSummary.slotsReady and type(menuSummary.slots) == "table" then
			for _, sl in ipairs(menuSummary.slots) do
				if sl.occupied then
					firstOccupied = sl
					break
				end
			end
		end

		local playBtn = UIKit.MakeButton({
			Name = "BtnPlay",
			Text = if firstOccupied then "ПРОДОЛЖИТЬ" else "ИГРАТЬ",
			Size = UDim2.new(1, 0, 0, 52),
			TextSize = 17,
			BackgroundColor3 = UIKit.Theme.Primary,
			StrokeColor = UIKit.Theme.BorderBright,
			LayoutOrder = 7,
			OnClick = function()
				if busy then return end
				confirmDeleteSlot = nil
				if firstOccupied and sendRequest then
					busy = true
					local res = sendRequest("SelectSlot", { slotId = firstOccupied.slotId })
					busy = false
					if res and res.ok and res.state then
						SoundFX.Cash()
						MainMenu.Close()
						if onEnteredGame then
							onEnteredGame(res.state)
						end
						return
					end
				end
				if sendRequest then
					busy = true
					local res = sendRequest("GetMenuState")
					busy = false
					if res and res.extra and res.extra.menu then
						menuSummary = res.extra.menu
					end
				end
				currentScreen = "Slots"
				renderScreen()
			end,
			Parent = contentFrame,
		})
		if firstOccupied then
			UIKit.MakeLabel({
				Text = "СЛОТ " .. tostring(firstOccupied.slotId),
				Size = UDim2.fromOffset(66, 24),
				Position = UDim2.new(1, -12, 0.5, 0),
				AnchorPoint = Vector2.new(1, 0.5),
				BackgroundTransparency = 0,
				BackgroundColor3 = UIKit.Theme.Bg,
				TextColor3 = UIKit.Theme.Text,
				Font = UIKit.FontMono,
				TextSize = 12,
				TextXAlignment = Enum.TextXAlignment.Center,
				Parent = playBtn,
			})
			UIKit.AddStroke(playBtn:FindFirstChildOfClass("TextLabel") :: Instance, UIKit.Theme.BorderBright, 1, 0)
		end

		UIKit.MakeButton({
			Name = "BtnSlots",
			Text = "СЛОТЫ СОХРАНЕНИЯ",
			Size = UDim2.new(1, 0, 0, 48),
			TextSize = 15,
			BackgroundColor3 = UIKit.Theme.Card,
			LayoutOrder = 8,
			OnClick = function()
				if busy then return end
				confirmDeleteSlot = nil
				if sendRequest then
					busy = true
					local res = sendRequest("GetMenuState")
					busy = false
					if res and res.extra and res.extra.menu then
						menuSummary = res.extra.menu
					end
				end
				currentScreen = "Slots"
				renderScreen()
			end,
			Parent = contentFrame,
		})

		UIKit.MakeButton({
			Name = "BtnSettings",
			Text = "НАСТРОЙКИ",
			Size = UDim2.new(1, 0, 0, 48),
			TextSize = 15,
			BackgroundColor3 = UIKit.Theme.Card,
			LayoutOrder = 9,
			OnClick = function()
				currentScreen = "Settings"
				renderScreen()
			end,
			Parent = contentFrame,
		})

	elseif currentScreen == "Settings" then
		UIKit.MakeLabel({
			Text = "Настройки",
			Size = UDim2.new(1, 0, 0, 30),
			TextSize = 24,
			Font = UIKit.FontBold,
			LayoutOrder = 1,
			Parent = contentFrame,
		})
		local card = UIKit.MakeFrame({
			Size = UDim2.new(1, 0, 0, 0),
			AutomaticSize = Enum.AutomaticSize.Y,
			BackgroundColor3 = UIKit.Theme.Card,
			Stroke = true,
			Corner = 10,
			Padding = 14,
			LayoutOrder = 2,
			Parent = contentFrame,
		})
		UIKit.MakeList(card, 10)
		UIKit.MakeLabel({
			Text = "Нажмите на параметр, чтобы переключить значение:",
			TextColor3 = UIKit.Theme.Muted,
			TextSize = 12,
			AutomaticSize = Enum.AutomaticSize.Y,
			LayoutOrder = 1,
			Parent = card,
		})
		local function cycleVal(opts, cur)
			for idx, v in ipairs(opts) do
				if v == cur then
					return opts[(idx % #opts) + 1]
				end
			end
			return opts[1]
		end
		local settingRows = {
			{ key = "sfxVolume", name = "Громкость SFX", opts = { 0, 0.25, 0.5, 0.75, 1.0 }, fmt = function(v) return string.format("%d%%", math.round(v * 100)) end },
			{ key = "ambientVolume", name = "Фон гаража", opts = { 0, 0.25, 0.5, 0.75, 1.0 }, fmt = function(v) return string.format("%d%%", math.round(v * 100)) end },
			{ key = "zoomSensitivity", name = "Чувствительность зума", opts = { 0.6, 1.0, 1.4, 1.8 }, fmt = function(v) return string.format("%.1fx", v) end },
			{ key = "postFx", name = "Постобработка", opts = { true, false }, fmt = function(v) return if v then "Вкл" else "Выкл" end },
			{ key = "showHints", name = "Подсказки верстака", opts = { true, false }, fmt = function(v) return if v then "Вкл" else "Выкл" end },
		}
		for i, item in ipairs(settingRows) do
			local r = makeRow(card, i + 1, 8)
			UIKit.MakeLabel({ Text = item.name, Size = UDim2.new(1, -110, 0, 26), TextSize = 13, Parent = r })
			local curVal = GameSettings.Get(item.key)
			UIKit.MakeButton({
				Name = "Setting_" .. item.key,
				Text = item.fmt(curVal),
				Size = UDim2.fromOffset(96, 28),
				BackgroundColor3 = UIKit.Theme.Accent,
				OnClick = function()
					GameSettings.Set(item.key, cycleVal(item.opts, curVal))
					SoundFX.Click(1.1)
					renderScreen()
				end,
				Parent = r,
			})
		end

		UIKit.MakeLabel({
			Name = "GarageAudioCredits",
			Text = "Записи гаража\nПК — dav0r (Freesound), вентиляция — Joseph SARDIN (BigSoundBank), CC0.\nПайка — фрагмент «Sizzling Wet Sponge», Weave of K. (kev_durr), Freesound, CC BY 4.0. Запись обработана и зациклена. Интерфейс — Kenney, CC0.",
			TextColor3 = UIKit.Theme.Muted,
			TextSize = 12,
			AutomaticSize = Enum.AutomaticSize.Y,
			LayoutOrder = 8,
			Parent = card,
		})

		UIKit.MakeButton({
			Name = "BtnBackFromSettings",
			Text = "Назад",
			Size = UDim2.fromOffset(140, 38),
			BackgroundColor3 = UIKit.Theme.PanelAlt,
			LayoutOrder = 3,
			OnClick = function()
				currentScreen = "Title"
				renderScreen()
			end,
			Parent = contentFrame,
		})

	elseif currentScreen == "Slots" then
		UIKit.MakeLabel({
			Text = "Слоты сохранения",
			Size = UDim2.new(1, 0, 0, 28),
			TextSize = 24,
			Font = UIKit.FontBold,
			LayoutOrder = 1,
			Parent = contentFrame,
		})
		UIKit.MakeLabel({
			Text = "Все изменения прогресса сохраняются автоматически.",
			Size = UDim2.new(1, 0, 0, 18),
			TextSize = 12,
			TextColor3 = UIKit.Theme.Muted,
			LayoutOrder = 2,
			Parent = contentFrame,
		})

		local slotsReady = menuSummary and menuSummary.slotsReady
		local status = menuSummary and menuSummary.dataStoreStatus
		local slotsList = if slotsReady then menuSummary.slots else {}
		if not slotsReady then
			UIKit.MakeLabel({
				Text = if status == "unavailable" then "Не удалось загрузить слоты. Попробуйте снова." else "Загружаем ваши слоты…",
				Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y,
				TextColor3 = UIKit.Theme.Muted, TextSize = 14, LayoutOrder = 3, Parent = contentFrame,
			})
			UIKit.MakeButton({
				Name = "RetryLoadSlots", Text = "Повторить загрузку", Size = UDim2.fromOffset(175, 38),
				LayoutOrder = 4, BackgroundColor3 = UIKit.Theme.Accent, Parent = contentFrame,
				Disabled = status == "loading",
				OnClick = function()
					if busy or not sendRequest then return end
					busy = true
					local response = sendRequest("RetryLoadSlots")
					busy = false
					if response.extra and response.extra.menu then
						menuSummary = response.extra.menu
					end
					renderScreen()
				end,
			})
		end

		for i, sl in ipairs(slotsList) do
			local card = UIKit.MakeFrame({
				Name = "Slot_" .. tostring(sl.slotId),
				Size = UDim2.new(1, 0, 0, 0),
				AutomaticSize = Enum.AutomaticSize.Y,
				BackgroundColor3 = UIKit.Theme.Card,
				Stroke = true,
				StrokeColor = if sl.occupied then UIKit.Theme.Accent else UIKit.Theme.Border,
				Corner = 10,
				Padding = 12,
				LayoutOrder = 2 + i,
				Parent = contentFrame,
			})
			UIKit.MakeList(card, 8)

			local head = makeRow(card, 1, 8)
			UIKit.MakeLabel({
				Text = string.format("Слот #%d", sl.slotId),
				Size = UDim2.fromOffset(0, 22),
				AutomaticSize = Enum.AutomaticSize.X,
				TextSize = 15,
				Font = UIKit.FontBold,
				Parent = head,
			})
			if sl.occupied then
				UIKit.MakeBadge(head, sl.difficultyName or sl.difficultyId or "Профиль", UIKit.Theme.PanelAlt, UIKit.Theme.Cyan, 2)
				local ts = sl.lastSavedAt and os.date("%H:%M:%S", sl.lastSavedAt) or "--:--"
				UIKit.MakeLabel({
					Text = string.format("%s  •  ★ %.2f  •  Заказов: %d  •  Сохр: %s", UIKit.FormatMoney(sl.cash), sl.rating or 3.8, sl.completedOrders or 0, ts),
					TextSize = 12,
					Font = UIKit.FontMono,
					TextColor3 = UIKit.Theme.Green,
					AutomaticSize = Enum.AutomaticSize.Y,
					LayoutOrder = 2,
					Parent = card,
				})
				local btns = makeRow(card, 3, 8)
				UIKit.MakeButton({
					Name = "Continue_" .. tostring(sl.slotId),
					Text = "Продолжить",
					Size = UDim2.fromOffset(145, 32),
					BackgroundColor3 = UIKit.Theme.GreenDark,
					OnClick = function()
						if busy or not sendRequest then return end
						busy = true
						local res = sendRequest("SelectSlot", { slotId = sl.slotId })
						busy = false
						if res and res.ok and res.state then
							SoundFX.Cash()
							MainMenu.Close()
							if onEnteredGame then
								onEnteredGame(res.state)
							end
						elseif res and res.extra and res.extra.needsDifficulty then
							pendingSlotId = sl.slotId
							currentScreen = "Difficulty"
							renderScreen()
						elseif res and res.message and pushToast then
							pushToast(res.message, UIKit.Theme.Red)
						end
					end,
					Parent = btns,
				})
				local isConfirm = (confirmDeleteSlot == sl.slotId)
				UIKit.MakeButton({
					Name = "Delete_" .. tostring(sl.slotId),
					Text = if isConfirm then "Точно удалить?" else "Удалить",
					Size = UDim2.fromOffset(125, 32),
					BackgroundColor3 = if isConfirm then UIKit.Theme.Red else UIKit.Theme.PanelAlt,
					OnClick = function()
						if not isConfirm then
							confirmDeleteSlot = sl.slotId
							renderScreen()
						else
							confirmDeleteSlot = nil
							if sendRequest then
								local res = sendRequest("DeleteSlot", { slotId = sl.slotId })
								if res and res.extra and res.extra.menu then
									menuSummary = res.extra.menu
								end
								if res and not res.ok and pushToast then
									pushToast(res.message, UIKit.Theme.Amber)
								end
								renderScreen()
							end
						end
					end,
					Parent = btns,
				})
			else
				UIKit.MakeBadge(head, "ПУСТОЙ", UIKit.Theme.PanelAlt, UIKit.Theme.Muted, 2)
				UIKit.MakeButton({
					Name = "NewSlot_" .. tostring(sl.slotId),
					Text = "Начать новую игру",
					Size = UDim2.fromOffset(185, 34),
					BackgroundColor3 = UIKit.Theme.Primary,
					LayoutOrder = 2,
					OnClick = function()
						pendingSlotId = sl.slotId
						currentScreen = "Difficulty"
						renderScreen()
					end,
					Parent = card,
				})
			end
		end

		UIKit.MakeButton({
			Name = "BtnBackFromSlots",
			Text = "Назад",
			Size = UDim2.fromOffset(140, 36),
			BackgroundColor3 = UIKit.Theme.PanelAlt,
			LayoutOrder = 10,
			OnClick = function()
				confirmDeleteSlot = nil
				currentScreen = "Title"
				renderScreen()
			end,
			Parent = contentFrame,
		})

	elseif currentScreen == "Difficulty" then
		UIKit.MakeLabel({
			Text = string.format("Новый профиль • Слот #%d", pendingSlotId),
			Size = UDim2.new(1, 0, 0, 28),
			TextSize = 22,
			Font = UIKit.FontBold,
			LayoutOrder = 1,
			Parent = contentFrame,
		})
		UIKit.MakeLabel({
			Text = "Выберите сложность мастерской:",
			Size = UDim2.new(1, 0, 0, 18),
			TextSize = 12,
			TextColor3 = UIKit.Theme.Muted,
			LayoutOrder = 2,
			Parent = contentFrame,
		})

		for idx, diffId in ipairs(Difficulties.Order) do
			local preset = Difficulties.Presets[diffId]
			local card = UIKit.MakeFrame({
				Name = "MenuDiff_" .. diffId,
				Size = UDim2.new(1, 0, 0, 0),
				AutomaticSize = Enum.AutomaticSize.Y,
				BackgroundColor3 = UIKit.Theme.Card,
				Stroke = true,
				Corner = 10,
				Padding = 12,
				StrokeColor = if diffId == "Engineer" then UIKit.Theme.Accent elseif diffId == "Hobby" then UIKit.Theme.GreenDark else UIKit.Theme.RedDark,
				LayoutOrder = 2 + idx,
				Parent = contentFrame,
			})
			UIKit.MakeList(card, 6)
			UIKit.MakeLabel({
				Text = preset.Name,
				TextSize = 15,
				Font = UIKit.FontBold,
				AutomaticSize = Enum.AutomaticSize.Y,
				LayoutOrder = 1,
				Parent = card,
			})
			UIKit.MakeLabel({
				Text = preset.Desc,
				TextSize = 12,
				TextColor3 = UIKit.Theme.Muted,
				AutomaticSize = Enum.AutomaticSize.Y,
				LayoutOrder = 2,
				Parent = card,
			})
			UIKit.MakeButton({
				Name = "StartDiff_" .. diffId,
				Text = "Создать и войти в гараж",
				Size = UDim2.fromOffset(205, 32),
				BackgroundColor3 = if diffId == "Engineer" then UIKit.Theme.Accent elseif diffId == "Hobby" then UIKit.Theme.GreenDark else UIKit.Theme.RedDark,
				LayoutOrder = 3,
				OnClick = function()
					if busy or not sendRequest then return end
					busy = true
					local res = sendRequest("StartNewSlotDifficulty", { slotId = pendingSlotId, difficultyId = diffId })
					busy = false
					if res and res.ok and res.state then
						SoundFX.Cash()
						MainMenu.Close()
						if onEnteredGame then
							onEnteredGame(res.state)
						end
						if res.message and pushToast then
							pushToast(res.message, UIKit.Theme.Green)
						end
					elseif res and res.message and pushToast then
						pushToast(res.message, UIKit.Theme.Red)
					end
				end,
				Parent = card,
			})
		end

		UIKit.MakeButton({
			Name = "BtnCustomDifficulty",
			Text = "Настроить вручную (Кастом)",
			Size = UDim2.new(1, 0, 0, 36),
			BackgroundColor3 = UIKit.Theme.PanelAlt,
			LayoutOrder = 9,
			OnClick = function()
				currentScreen = "CustomDifficulty"
				renderScreen()
			end,
			Parent = contentFrame,
		})

		UIKit.MakeButton({
			Name = "BtnBackToSlots",
			Text = "К слотам сохранения",
			Size = UDim2.fromOffset(180, 36),
			BackgroundColor3 = UIKit.Theme.PanelAlt,
			LayoutOrder = 10,
			OnClick = function()
				currentScreen = "Slots"
				renderScreen()
			end,
			Parent = contentFrame,
		})

	elseif currentScreen == "CustomDifficulty" then
		UIKit.MakeLabel({
			Text = string.format("Кастомная настройка • Слот #%d", pendingSlotId),
			Size = UDim2.new(1, 0, 0, 28),
			TextSize = 20,
			Font = UIKit.FontBold,
			LayoutOrder = 1,
			Parent = contentFrame,
		})
		local card = UIKit.MakeFrame({
			Size = UDim2.new(1, 0, 0, 0),
			AutomaticSize = Enum.AutomaticSize.Y,
			BackgroundColor3 = UIKit.Theme.Card,
			Stroke = true,
			Padding = 12,
			LayoutOrder = 2,
			Parent = contentFrame,
		})
		UIKit.MakeList(card, 8)
		local function cycleOption(opts, cur)
			for idx, v in ipairs(opts) do
				if v == cur then
					return opts[(idx % #opts) + 1]
				end
			end
			return opts[1]
		end
		local customRows = {
			{ key = "startCash", name = "Стартовые деньги", opts = { 180, 300, 500, 1000 }, fmt = function(v) return "$" .. tostring(v) end },
			{ key = "rentEnabled", name = "Аренда и свет", opts = { true, false }, fmt = function(v) return if v then "Вкл" else "Выкл" end },
			{ key = "partBreakage", name = "Поломка деталей", opts = { true, false }, fmt = function(v) return if v then "Вкл" else "Выкл" end },
			{
				key = "marketDynamic",
				name = "Динамика рынка",
				opts = { "Calm", "Real", "Crisis" },
				fmt = function(v) return if v == "Calm" then "Спокойная" elseif v == "Crisis" then "Кризис" else "Реальная" end,
			},
			{
				key = "repDecay",
				name = "Падение репутации",
				opts = { "Minimal", "Slow", "Balanced", "Fast" },
				fmt = function(v) return if v == "Minimal" then "Миним." elseif v == "Slow" then "Медл." elseif v == "Fast" then "Быстро" else "Баланс" end,
			},
			{
				key = "defectLevel",
				name = "Брак поставщиков",
				opts = { "Low", "Normal", "High", "Extreme" },
				fmt = function(v) return if v == "Low" then "Низкий" elseif v == "High" then "Высокий" elseif v == "Extreme" then "Макс." else "Обычный" end,
			},
		}
		for idx, item in ipairs(customRows) do
			local r = makeRow(card, idx, 8)
			UIKit.MakeLabel({ Text = item.name, Size = UDim2.new(1, -124, 0, 26), TextSize = 13, Parent = r })
			local curVal = customOpts[item.key]
			UIKit.MakeButton({
				Name = "CustomOpt_" .. item.key,
				Text = item.fmt(curVal),
				Size = UDim2.fromOffset(112, 28),
				BackgroundColor3 = UIKit.Theme.Accent,
				OnClick = function()
					customOpts[item.key] = cycleOption(item.opts, curVal)
					SoundFX.Click(1.1)
					renderScreen()
				end,
				Parent = r,
			})
		end

		UIKit.MakeButton({
			Name = "StartCustomDifficulty",
			Text = "Создать и войти в гараж",
			Size = UDim2.new(1, 0, 0, 38),
			BackgroundColor3 = UIKit.Theme.Primary,
			LayoutOrder = 3,
			OnClick = function()
				if busy or not sendRequest then return end
				busy = true
				local res = sendRequest("StartNewSlotDifficulty", {
					slotId = pendingSlotId,
					difficultyId = "Custom",
					customOptions = customOpts,
				})
				busy = false
				if res and res.ok and res.state then
					SoundFX.Cash()
					MainMenu.Close()
					if onEnteredGame then
						onEnteredGame(res.state)
					end
					if res.message and pushToast then
						pushToast(res.message, UIKit.Theme.Green)
					end
				elseif res and res.message and pushToast then
					pushToast(res.message, UIKit.Theme.Red)
				end
			end,
			Parent = contentFrame,
		})

		UIKit.MakeButton({
			Name = "BtnBackToDifficulty",
			Text = "К пресетам сложности",
			Size = UDim2.fromOffset(195, 36),
			BackgroundColor3 = UIKit.Theme.PanelAlt,
			LayoutOrder = 4,
			OnClick = function()
				currentScreen = "Difficulty"
				renderScreen()
			end,
			Parent = contentFrame,
		})
	end
end

function MainMenu.Init(playerGui: Instance, reqFn, enteredFn, toastFn)
	sendRequest = reqFn
	onEnteredGame = enteredFn
	pushToast = toastFn

	local gui = Instance.new("ScreenGui")
	gui.Name = "MainMenuGui"
	gui.IgnoreGuiInset = true
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 50
	gui.Enabled = false
	gui.Parent = playerGui
	menuGui = gui

	local sidebar = UIKit.MakeFrame({
		Name = "MenuSidebar",
		Size = UDim2.new(0.32, 0, 1, 0),
		BackgroundColor3 = UIKit.Theme.Bg,
		BackgroundTransparency = 0,
		Stroke = true,
		StrokeColor = UIKit.Theme.Border,
		StrokeThickness = 2,
		Corner = false,
		Parent = gui,
	})
	local sbPad = Instance.new("UIPadding")
	sbPad.PaddingTop = UDim.new(0, 56)
	sbPad.PaddingBottom = UDim.new(0, 24)
	sbPad.PaddingLeft = UDim.new(0, 28)
	sbPad.PaddingRight = UDim.new(0, 28)
	sbPad.Parent = sidebar
	local function fitSidebar()
		local width = gui.AbsoluteSize.X
		if width <= 0 then return end
		sidebar.Size = UDim2.new(0, math.clamp(math.round(width * 0.34), math.min(340, width), math.min(440, width)), 1, 0)
		local pad = if width < 600 then 18 else 28
		sbPad.PaddingLeft = UDim.new(0, pad)
		sbPad.PaddingRight = UDim.new(0, pad)
		sbPad.PaddingTop = UDim.new(0, if width < 600 then 46 else 56)
		if saveInfoStrip then
			saveInfoStrip.Visible = saveInfoStrip.Visible and width >= 760
		end
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fitSidebar)
	fitSidebar()

	contentFrame = UIKit.MakeScroll({
		Name = "Content", Size = UDim2.new(1, 0, 1, -34), ScrollBarThickness = 4,
		ListPadding = 10, Parent = sidebar,
	})

	statusFooter = UIKit.MakeLabel({
		Name = "SaveFooter",
		Text = "Облачное автосохранение",
		Size = UDim2.new(1, 0, 0, 24),
		Position = UDim2.new(0, 0, 1, 0),
		AnchorPoint = Vector2.new(0, 1),
		TextSize = 12,
		Font = UIKit.FontMono,
		TextColor3 = UIKit.Theme.Muted,
		Parent = sidebar,
	})

	saveInfoStrip = UIKit.MakeFrame({
		Name = "SaveInfoStrip",
		Size = UDim2.fromOffset(0, 48),
		AutomaticSize = Enum.AutomaticSize.X,
		Position = UDim2.new(1, -24, 1, -24),
		AnchorPoint = Vector2.new(1, 1),
		BackgroundColor3 = UIKit.Theme.Bg,
		Stroke = true,
		StrokeColor = UIKit.Theme.Border,
		StrokeThickness = 2,
		Corner = false,
		Visible = false,
		Parent = gui,
	})
	UIKit.MakeList(saveInfoStrip, 0, Enum.FillDirection.Horizontal).VerticalAlignment = Enum.VerticalAlignment.Center

	panelRoot = sidebar
end

function MainMenu.Open(summary: { [string]: any }?, screenName: string?)
	if not menuGui then
		return
	end
	if summary then
		menuSummary = summary
	end
	currentScreen = screenName or "Title"
	confirmDeleteSlot = nil
	isOpen = true

	local cam = Workspace.CurrentCamera
	if cam then
		savedFov = cam.FieldOfView
		cam.CameraType = Enum.CameraType.Scriptable
		cam.FieldOfView = 62
	end
	lockCharacter(true)

	menuGui.Enabled = true
	if panelRoot then
		UIKit.TweenOpen(panelRoot)
	end
	renderScreen()

	if renderConn then
		renderConn:Disconnect()
	end
	renderConn = RunService.RenderStepped:Connect(updateCameraLoop)
end

function MainMenu.UpdateSummary(summary)
	if summary then
		menuSummary = summary
		if isOpen then renderScreen() end
	end
end

function MainMenu.Close()
	if not isOpen or not menuGui then
		return
	end
	isOpen = false
	if renderConn then
		renderConn:Disconnect()
		renderConn = nil
	end
	menuGui.Enabled = false
	lockCharacter(false)
	local cam = Workspace.CurrentCamera
	if cam then
		cam.CameraType = Enum.CameraType.Custom
		cam.FieldOfView = savedFov
	end
end

function MainMenu.IsOpen(): boolean
	return isOpen
end

function MainMenu.GetState(): { [string]: any }
	return {
		isOpen = isOpen,
		screen = currentScreen,
		pendingSlotId = pendingSlotId,
		summary = menuSummary,
	}
end

return MainMenu
