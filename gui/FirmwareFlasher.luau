local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Boards = require(Shared:WaitForChild("Registry"):WaitForChild("Boards"))

local UIKit = require(script.Parent:WaitForChild("UIKit"))
local SoundFX = require(script.Parent:WaitForChild("SoundFX"))

local FirmwareFlasher = {}

local modalRoot: Frame? = nil
local mcuLbl: TextLabel? = nil
local statusLbl: TextLabel? = nil
local progressFill: Frame? = nil
local choicesHolder: Frame? = nil

local invokeFn: ((string, { [string]: any }?) -> { [string]: any })? = nil
local onSuccessFn: (() -> ())? = nil
local flashing = false
local open = false

function FirmwareFlasher.IsOpen(): boolean
	return open
end

function FirmwareFlasher.Close()
	if flashing then return end
	open = false
	if modalRoot then
		modalRoot.Visible = false
	end
end

function FirmwareFlasher.Init(parentGui: Instance, invoker, onSuccess)
	invokeFn = invoker
	onSuccessFn = onSuccess

	if modalRoot and modalRoot.Parent then
		modalRoot:Destroy()
	end

	local overlay = Instance.new("Frame")
	overlay.Name = "FirmwareFlasherModal"
	overlay.Size = UDim2.fromScale(1, 1)
	overlay.BackgroundColor3 = Color3.fromRGB(16, 17, 19)
	overlay.BackgroundTransparency = 0.45
	overlay.Visible = false
	overlay.ZIndex = 40
	overlay.Active = true
	overlay.Parent = parentGui
	modalRoot = overlay

	local card = UIKit.MakeFrame({
		Name = "FlasherWindow",
		Size = UDim2.fromOffset(480, 360),
		Position = UDim2.fromScale(0.5, 0.5),
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundColor3 = UIKit.Theme.Paper,
		Stroke = true,
		StrokeColor = Color3.fromRGB(74, 72, 67),
		StrokeThickness = 2,
		Corner = false,
		Padding = 0,
		Parent = overlay,
	})
	card.ZIndex = 41

	local tBar = UIKit.MakeFrame({
		Name = "TitleBar",
		Size = UDim2.new(1, 0, 0, 36),
		BackgroundColor3 = UIKit.Theme.Accent,
		Corner = false,
		Padding = 10,
		PaddingY = 4,
		Parent = card,
	})

	UIKit.MakeLabel({
		Text = "Программатор USB-C (DFU)",
		Size = UDim2.new(1, -40, 1, 0),
		Font = UIKit.FontBold,
		TextSize = 15,
		TextColor3 = UIKit.Theme.Text,
		Parent = tBar,
	})

	UIKit.MakeButton({
		Name = "BtnCloseFlasher",
		Text = "×",
		Size = UDim2.fromOffset(26, 24),
		Position = UDim2.new(1, 0, 0.5, 0),
		AnchorPoint = Vector2.new(1, 0.5),
		BackgroundColor3 = UIKit.Theme.Chrome,
		TextColor3 = UIKit.Theme.Ink,
		StrokeColor = Color3.fromRGB(74, 72, 67),
		OnClick = FirmwareFlasher.Close,
		Parent = tBar,
	})

	local body = UIKit.MakeFrame({
		Name = "Body",
		Size = UDim2.new(1, 0, 1, -36),
		Position = UDim2.fromOffset(0, 36),
		BackgroundTransparency = 1,
		Corner = false,
		Padding = 14,
		Parent = card,
	})

	mcuLbl = UIKit.MakeLabel({
		Text = "Контроллер: ...",
		Size = UDim2.new(1, 0, 0, 28),
		Position = UDim2.fromOffset(0, 0),
		BackgroundTransparency = 0,
		BackgroundColor3 = UIKit.Theme.PaperAlt,
		Font = UIKit.FontMono,
		TextSize = 12,
		TextColor3 = UIKit.Theme.Ink,
		Parent = body,
	})
	UIKit.AddPadding(mcuLbl, 8, 2)
	UIKit.AddStroke(mcuLbl, UIKit.Theme.BorderPaper, 1, 0)

	local pTrack = UIKit.MakeFrame({
		Size = UDim2.new(1, 0, 0, 20),
		Position = UDim2.fromOffset(0, 38),
		BackgroundColor3 = Color3.fromRGB(220, 215, 206),
		Stroke = true,
		StrokeColor = UIKit.Theme.BorderPaper,
		Corner = false,
		Parent = body,
	})
	local pFill = Instance.new("Frame")
	pFill.Size = UDim2.fromScale(0, 1)
	pFill.BackgroundColor3 = UIKit.Theme.GreenDark
	pFill.BorderSizePixel = 0
	pFill.Parent = pTrack
	progressFill = pFill

	statusLbl = UIKit.MakeLabel({
		Text = "Выберите образ прошивки для записи в контроллер:",
		Size = UDim2.new(1, 0, 0, 32),
		Position = UDim2.fromOffset(0, 64),
		TextSize = 13,
		TextColor3 = UIKit.Theme.InkMuted,
		TextWrapped = true,
		Parent = body,
	})

	local list = Instance.new("Frame")
	list.Name = "FirmwareChoices"
	list.Size = UDim2.new(1, 0, 1, -102)
	list.Position = UDim2.fromOffset(0, 100)
	list.BackgroundTransparency = 1
	list.Parent = body
	UIKit.MakeList(list, 8, Enum.FillDirection.Vertical)
	choicesHolder = list
end

function FirmwareFlasher.Open(boardState: { [string]: any }?)
	if not modalRoot or not boardState or flashing then
		return
	end
	local cfg = Boards.List[boardState.boardId]
	if not cfg or (not cfg.NeedsFlash and not cfg.OptionalFlash) then
		return
	end
	open = true
	modalRoot.Visible = true
	if mcuLbl then
		mcuLbl.Text = string.format("Плата: %s   |   Чип: %s", cfg.Name, cfg.FlashMcu or "MCU")
	end
	if progressFill then
		progressFill.Size = UDim2.fromScale(0, 1)
		progressFill.BackgroundColor3 = UIKit.Theme.GreenDark
	end
	if statusLbl then
		statusLbl.Text = if cfg.OptionalFlash
			then "USB-DFU подключён. Опциональная калибровка (улучшает КПД/шум/нагрев и чертёж):"
			else "USB-DFU подключён. Выберите совместимую прошивку:"
		statusLbl.TextColor3 = UIKit.Theme.InkMuted
	end
	if choicesHolder then
		UIKit.ClearContent(choicesHolder)
		for idx, fid in ipairs(cfg.FlashChoices or {}) do
			local prof = Boards.FlashProfiles and Boards.FlashProfiles[fid]
			if prof then
				local btn = UIKit.MakeButton({
					Name = "FlashChoice_" .. fid,
					Text = string.format("%s (%d КБ)  |  %s", prof.Label, prof.SizeKb or 128, prof.Desc),
					Size = UDim2.new(1, 0, 0, 56),
					BackgroundColor3 = UIKit.Theme.PaperAlt,
					TextColor3 = UIKit.Theme.Ink,
					StrokeColor = UIKit.Theme.BorderPaper,
					TextSize = 13,
					LayoutOrder = idx,
					OnClick = function()
						if flashing or not invokeFn then return end
						flashing = true
						if statusLbl then
							statusLbl.Text = "Запись прошивки " .. prof.Label .. "..."
							statusLbl.TextColor3 = UIKit.Theme.Accent
						end
						task.spawn(function()
							for step = 1, 10 do
								if progressFill then
									progressFill.Size = UDim2.fromScale(step / 10, 1)
								end
								SoundFX.FlashTick()
								task.wait(0.11)
							end
							local res = invokeFn("FlashBoard", { firmwareId = fid })
							flashing = false
							if res and res.ok then
								if progressFill then
									progressFill.BackgroundColor3 = UIKit.Theme.GreenDark
								end
								if statusLbl then
									statusLbl.Text = res.message or "Запись завершена (CRC32 OK)"
									statusLbl.TextColor3 = UIKit.Theme.GreenDark
								end
								SoundFX.FlashDone()
								task.wait(0.35)
								open = false
								if modalRoot then
									modalRoot.Visible = false
								end
								if onSuccessFn then
									onSuccessFn()
								end
							else
								if progressFill then
									progressFill.BackgroundColor3 = UIKit.Theme.Red
								end
								if statusLbl then
									statusLbl.Text = (res and res.message) or "Ошибка проверки CRC!"
									statusLbl.TextColor3 = UIKit.Theme.Red
								end
								SoundFX.Beep(false)
							end
						end)
					end,
					Parent = choicesHolder,
				})
				btn.TextWrapped = true
			end
		end
	end
end

return FirmwareFlasher
