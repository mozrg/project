local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UIKit = require(script.Parent:WaitForChild("UIKit"))

local MessagesApp = {}

local selectedDialogueId: string? = nil

local STATUS_LABELS = {
	WaitingReply = "Ждёт ответа",
	Negotiating = "Обсуждение",
	Agreed = "Согласовано",
	InProgress = "В работе",
	Completed = "Сдан",
	Closed = "Закрыт",
	Declined = "Отказ",
	Expired = "Бронь вышла",
}

local function isOpen(status: string?): boolean
	return status == "WaitingReply" or status == "Negotiating" or status == "Agreed" or status == "InProgress"
end

function MessagesApp.SelectDialogue(id: string?)
	selectedDialogueId = id
end

function MessagesApp.GetSelectedId(): string?
	return selectedDialogueId
end

function MessagesApp.Render(body: Frame, st: { [string]: any }, h: { [string]: any })
	local dlgs = st.dialogues or {}
	local unreadN = st.unreadMessagesCount or 0
	h.makeWebChrome(
		body,
		"Messages",
		"messages.foundry.local/inbox",
		true,
		string.format("Новых · %d", unreadN),
		if unreadN > 0 then UIKit.Theme.Primary else UIKit.Theme.Chrome,
		if unreadN > 0 then UIKit.Theme.Text else UIKit.Theme.Ink
	)

	local stage = h.makeBox({
		Size = UDim2.new(1, 0, 1, -64),
		Position = UDim2.fromOffset(0, 64),
		Bg = UIKit.Theme.Paper,
		Pad = 10,
		Parent = body,
	})

	-- Sort dialogues: open/active first, then recent
	local sorted = {}
	for _, d in ipairs(dlgs) do
		table.insert(sorted, d)
	end
	table.sort(sorted, function(a, b)
		local oa = isOpen(a.status)
		local ob = isOpen(b.status)
		if oa ~= ob then
			return oa
		end
		local ma = a.messages and #a.messages > 0 and a.messages[#a.messages].at or 0
		local mb = b.messages and #b.messages > 0 and b.messages[#b.messages].at or 0
		return ma > mb
	end)

	local sel = nil
	for _, d in ipairs(sorted) do
		if d.id == selectedDialogueId then
			sel = d
			break
		end
	end
	if not sel and #sorted > 0 then
		sel = sorted[1]
		selectedDialogueId = sel.id
	end

	-- Left 36%: Conversation List
	local leftPane = h.makeBox({
		Size = UDim2.new(0.36, -6, 1, 0),
		Bg = UIKit.Theme.PaperAlt,
		StrokeCol = UIKit.Theme.BorderPaper,
		Clips = true,
		Parent = stage,
	})
	local leftHdr = h.makeBox({
		Size = UDim2.new(1, 0, 0, 34),
		Bg = UIKit.Theme.Chrome,
		Pad = { 10, 4 },
		Parent = leftPane,
	})
	h.makeLbl({
		Text = string.format("ПЕРЕПИСКИ (%d)", #sorted),
		Size = UDim2.fromScale(1, 1),
		Color = UIKit.Theme.Ink,
		Font = UIKit.FontBold,
		TextSize = 12,
		Parent = leftHdr,
	})

	local listScroll = h.makeScrollPane({
		Name = "MessagesListScroll",
		Size = UDim2.new(1, 0, 1, -34),
		Position = UDim2.fromOffset(0, 34),
		Bg = UIKit.Theme.PaperAlt,
		Pad = 6,
		ListGap = 6,
		Parent = leftPane,
	})

	if #sorted == 0 then
		h.makeLbl({
			Text = "Переписок пока нет.\nОткликнитесь на объявление в «Бирже» или откройте личное сообщение от клиента.",
			Size = UDim2.new(1, -8, 0, 76),
			Color = UIKit.Theme.InkMuted,
			TextSize = 12,
			AlignX = Enum.TextXAlignment.Center,
			Parent = listScroll,
		})
	else
		for idx, d in ipairs(sorted) do
			local isSel = (sel and sel.id == d.id)
			local stText = STATUS_LABELS[d.status] or tostring(d.status)
			local rowCard = h.makeBtn({
				Name = "DlgItem_" .. idx,
				Text = "",
				Size = UDim2.new(1, 0, 0, 68),
				Bg = if isSel then UIKit.Theme.Paper elseif d.unread then Color3.fromRGB(247, 238, 219) else UIKit.Theme.Chrome,
				StrokeCol = if isSel then UIKit.Theme.Accent elseif d.unread then UIKit.Theme.Primary else UIKit.Theme.BorderPaper,
				LayoutOrder = idx,
				OnClick = function()
					selectedDialogueId = d.id
					if d.unread then
						h.invoke("MarkDialogueRead", { dialogueId = d.id })
					else
						h.requestRender()
					end
				end,
				Parent = listScroll,
			})
			UIKit.AddPadding(rowCard, 8, 6)
			local originTag = if d.origin == "Direct" then "Личное" else "Биржа"
			h.makeLbl({
				Text = (if d.unread then "● " else "") .. (d.clientName or "Клиент"),
				Size = UDim2.new(1, -78, 0, 18),
				Color = UIKit.Theme.Ink,
				Font = UIKit.FontBold,
				TextSize = 12,
				Wrap = false,
				Truncate = true,
				Parent = rowCard,
			})
			h.makeLbl({
				Text = originTag,
				Size = UDim2.fromOffset(66, 16),
				Position = UDim2.fromScale(1, 0),
				AnchorPoint = Vector2.new(1, 0),
				Bg = if d.origin == "Direct" then UIKit.Theme.Accent else UIKit.Theme.Bg,
				Color = UIKit.Theme.Text,
				Font = UIKit.FontMono,
				TextSize = 10,
				AlignX = Enum.TextXAlignment.Center,
				Parent = rowCard,
			})
			h.makeLbl({
				Text = string.format("%s · %s", d.boardName or "Плата", UIKit.FormatMoney(d.currentReward)),
				Size = UDim2.new(1, 0, 0, 16),
				Position = UDim2.fromOffset(0, 21),
				Color = UIKit.Theme.InkMuted,
				TextSize = 11,
				Wrap = false,
				Truncate = true,
				Parent = rowCard,
			})
			local stCol = if d.status == "Agreed" or d.status == "InProgress"
				then UIKit.Theme.GreenDark
				elseif d.status == "WaitingReply" then UIKit.Theme.Accent
				elseif d.status == "Declined" or d.status == "Expired" then UIKit.Theme.RedDark
				else UIKit.Theme.InkMuted
			h.makeLbl({
				Text = stText,
				Size = UDim2.new(1, 0, 0, 15),
				Position = UDim2.fromOffset(0, 40),
				Color = stCol,
				Font = UIKit.FontMono,
				TextSize = 11,
				Wrap = false,
				Parent = rowCard,
			})
		end
	end

	-- Right 64%: Thread + Final Contract Card & Actions
	local rightPane = h.makeBox({
		Size = UDim2.new(0.64, -4, 1, 0),
		Position = UDim2.fromScale(1, 0),
		AnchorPoint = Vector2.new(1, 0),
		Bg = UIKit.Theme.PaperAlt,
		StrokeCol = UIKit.Theme.BorderPaper,
		Clips = true,
		Parent = stage,
	})

	if not sel then
		h.makeLbl({
			Text = "Выберите диалог слева или перейдите на вкладку «Биржа»",
			Size = UDim2.new(1, -24, 0, 40),
			Position = UDim2.fromOffset(12, 24),
			Color = UIKit.Theme.InkMuted,
			TextSize = 13,
			Parent = rightPane,
		})
		return
	end

	local topBar = h.makeBox({
		Size = UDim2.new(1, 0, 0, 56),
		Bg = UIKit.Theme.Chrome,
		StrokeCol = UIKit.Theme.BorderPaper,
		Pad = { 12, 6 },
		Parent = rightPane,
	})
	h.makeLbl({
		Text = string.format("%s — %s (%d шт.)", sel.clientName or "Клиент", sel.boardName or "Устройство", sel.quantity or 1),
		Size = UDim2.new(1, -135, 0, 20),
		Color = UIKit.Theme.Ink,
		Font = UIKit.FontBold,
		TextSize = 14,
		Wrap = false,
		Truncate = true,
		Parent = topBar,
	})
	h.makeLbl({
		Text = string.format("Условия: %s · %dс · Аванс %s%s", UIKit.FormatMoney(sel.currentReward), sel.currentDurationSec or 180, UIKit.FormatMoney(sel.prepay or 0), if sel.kind == "Repair" then " · Ремонт" else ""),
		Size = UDim2.new(1, -135, 0, 16),
		Position = UDim2.fromOffset(0, 22),
		Color = UIKit.Theme.InkMuted,
		Font = UIKit.FontMono,
		TextSize = 11,
		Wrap = false,
		Truncate = true,
		Parent = topBar,
	})
	h.makeLbl({
		Text = STATUS_LABELS[sel.status] or sel.status,
		Size = UDim2.fromOffset(124, 24),
		Position = UDim2.new(1, 0, 0.5, 0),
		AnchorPoint = Vector2.new(1, 0.5),
		Bg = UIKit.Theme.Bg,
		Color = UIKit.Theme.Text,
		Font = UIKit.FontMono,
		TextSize = 11,
		AlignX = Enum.TextXAlignment.Center,
		Parent = topBar,
	})

	local actionAreaH = if sel.status == "Agreed" then 118 elseif sel.status == "Negotiating" then 96 else 74
	local chatScroll = h.makeScrollPane({
		Name = "DialogueMessagesScroll",
		Size = UDim2.new(1, 0, 1, -(56 + actionAreaH)),
		Position = UDim2.fromOffset(0, 56),
		Bg = UIKit.Theme.Paper,
		Pad = 10,
		ListGap = 8,
		Parent = rightPane,
	})

	for mIdx, msg in ipairs(sel.messages or {}) do
		local isPlayer = (msg.sender == "Player")
		local isSys = (msg.sender == "System")
		local bubble = h.makeBox({
			Size = UDim2.new(1, 0, 0, 0),
			AutomaticSize = Enum.AutomaticSize.Y,
			Bg = if isSys then UIKit.Theme.Chrome elseif isPlayer then Color3.fromRGB(217, 229, 240) else UIKit.Theme.PaperAlt,
			StrokeCol = if isPlayer then UIKit.Theme.Accent else UIKit.Theme.BorderPaper,
			Pad = { 10, 6 },
			LayoutOrder = mIdx,
			Parent = chatScroll,
		})
		UIKit.MakeList(bubble, 2)
		h.makeLbl({
			Text = if isSys then "СИСТЕМА" elseif isPlayer then "ВЫ" else (sel.clientName or "КЛИЕНТ"),
			Size = UDim2.new(1, 0, 0, 14),
			Color = if isPlayer then UIKit.Theme.Accent else UIKit.Theme.InkMuted,
			Font = UIKit.FontMono,
			TextSize = 10,
			LayoutOrder = 1,
			Parent = bubble,
		})
		h.makeLbl({
			Text = msg.text or "",
			Size = UDim2.new(1, 0, 0, 0),
			AutomaticSize = Enum.AutomaticSize.Y,
			Color = UIKit.Theme.Ink,
			TextSize = 12,
			LayoutOrder = 2,
			Parent = bubble,
		})
	end

	-- Bottom Control / Final Card Bar
	local actBox = h.makeBox({
		Size = UDim2.new(1, 0, 0, actionAreaH),
		Position = UDim2.fromScale(0, 1),
		AnchorPoint = Vector2.new(0, 1),
		Bg = UIKit.Theme.Chrome,
		StrokeCol = UIKit.Theme.BorderPaper,
		Pad = 10,
		Parent = rightPane,
	})

	if sel.status == "WaitingReply" then
		local left = math.max(0, (sel.replyDueAt or 0) - (os.time() + h.getServerOffset()))
		local waitLbl = h.makeLbl({
			Text = string.format("Клиент думает (%ds)… Можно спокойно работать на верстаке.", left),
			Size = UDim2.new(1, 0, 0, 20),
			Color = UIKit.Theme.Accent,
			Font = UIKit.FontBold,
			TextSize = 12,
			Parent = actBox,
		})
		h.registerLiveTimer(waitLbl, sel.replyDueAt or 0, "Клиент думает (", ")…", UIKit.Theme.Accent, UIKit.Theme.Primary)
		h.makeBtn({
			Text = "Отозвать отклик (без штрафа)",
			Size = UDim2.fromOffset(210, 28),
			Position = UDim2.fromOffset(0, 26),
			Bg = UIKit.Theme.Paper,
			Color = UIKit.Theme.Ink,
			StrokeCol = UIKit.Theme.BorderPaper,
			OnClick = function()
				h.invoke("WithdrawDialogue", { dialogueId = sel.id })
			end,
			Parent = actBox,
		})
	elseif sel.status == "Negotiating" then
		local r1 = h.makeRow(actBox, 1, 6)
		h.makeBtn({
			Text = "Согласовать условия",
			Size = UDim2.fromOffset(172, 32),
			Bg = UIKit.Theme.GreenDark,
			LayoutOrder = 1,
			OnClick = function()
				h.invoke("AcceptDialogueTerms", { dialogueId = sel.id })
			end,
			Parent = r1,
		})
		h.makeBtn({
			Text = "Отказаться (без штрафа)",
			Size = UDim2.fromOffset(170, 32),
			Bg = UIKit.Theme.Paper,
			Color = UIKit.Theme.Ink,
			StrokeCol = UIKit.Theme.BorderPaper,
			LayoutOrder = 2,
			OnClick = function()
				h.invoke("WithdrawDialogue", { dialogueId = sel.id })
			end,
			Parent = r1,
		})
		local r2 = h.makeRow(actBox, 2, 6)
		r2.Position = UDim2.fromOffset(0, 40)
		local used = sel.playerCounterUsed == true
		h.makeBtn({
			Text = "Встречное: +15% цены",
			Size = UDim2.fromOffset(168, 28),
			Bg = if used then UIKit.Theme.PaperAlt else UIKit.Theme.Accent,
			Color = if used then UIKit.Theme.InkMuted else UIKit.Theme.Text,
			StrokeCol = UIKit.Theme.BorderPaper,
			Disabled = used,
			TextSize = 11,
			LayoutOrder = 1,
			OnClick = function()
				h.invoke("SendCounterOffer", {
					dialogueId = sel.id,
					proposedPrice = math.round((sel.currentReward or 50) * 1.15),
					proposedDurationSec = sel.currentDurationSec,
				})
			end,
			Parent = r2,
		})
		h.makeBtn({
			Text = "Встречное: +60с срока",
			Size = UDim2.fromOffset(168, 28),
			Bg = if used then UIKit.Theme.PaperAlt else UIKit.Theme.Paper,
			Color = if used then UIKit.Theme.InkMuted else UIKit.Theme.Ink,
			StrokeCol = UIKit.Theme.BorderPaper,
			Disabled = used,
			TextSize = 11,
			LayoutOrder = 2,
			OnClick = function()
				h.invoke("SendCounterOffer", {
					dialogueId = sel.id,
					proposedPrice = sel.currentReward,
					proposedDurationSec = (sel.currentDurationSec or 180) + 60,
				})
			end,
			Parent = r2,
		})
	elseif sel.status == "Agreed" then
		local nowSrv = os.time() + h.getServerOffset()
		local resLeft = math.max(0, (sel.reservedUntil or 0) - nowSrv)
		local resLbl = h.makeLbl({
			Text = string.format("ИТОГОВАЯ КАРТОЧКА · %s · Аванс %s · Бронь ", UIKit.FormatMoney(sel.currentReward), UIKit.FormatMoney(sel.prepay or 0)),
			Size = UDim2.new(1, 0, 0, 18),
			Color = UIKit.Theme.GreenDark,
			Font = UIKit.FontBold,
			TextSize = 12,
			Parent = actBox,
		})
		h.registerLiveTimer(
			resLbl,
			sel.reservedUntil or 0,
			string.format("ИТОГ: %s · Аванс %s · Бронь ", UIKit.FormatMoney(sel.currentReward), UIKit.FormatMoney(sel.prepay or 0)),
			"",
			UIKit.Theme.GreenDark,
			UIKit.Theme.Red
		)
		local benchBusy = (st.activeOrder ~= nil) or (sel.kind == "Repair" and st.activeBoard ~= nil)
		local reasonTxt = if st.activeOrder
			then "Завершите текущий активный заказ, затем возьмите этот."
			elseif sel.kind == "Repair" and st.activeBoard then "Освободите коврик верстака от текущей платы для приёма ремонта."
			else string.format("Договорённость действует ещё %ds. Нажмите, чтобы запустить работу и получить аванс.", resLeft)
		h.makeLbl({
			Text = reasonTxt,
			Size = UDim2.new(1, 0, 0, 32),
			Position = UDim2.fromOffset(0, 20),
			Color = if benchBusy then UIKit.Theme.Primary else UIKit.Theme.InkMuted,
			TextSize = 11,
			Parent = actBox,
		})
		local bRow = h.makeRow(actBox, 3, 6)
		bRow.Position = UDim2.fromOffset(0, 58)
		h.makeBtn({
			Text = if benchBusy then "Перейти к верстаку" else "Взять в работу",
			Size = UDim2.fromOffset(175, 32),
			Bg = if benchBusy then UIKit.Theme.Accent else UIKit.Theme.Primary,
			LayoutOrder = 1,
			OnClick = function()
				if benchBusy then
					if h.goWorkbench then h.goWorkbench() end
				else
					h.invoke("ClaimDialogueOrder", { dialogueId = sel.id })
				end
			end,
			Parent = bRow,
		})
		h.makeBtn({
			Text = "Закрыть без штрафа",
			Size = UDim2.fromOffset(156, 32),
			Bg = UIKit.Theme.Paper,
			Color = UIKit.Theme.Ink,
			StrokeCol = UIKit.Theme.BorderPaper,
			LayoutOrder = 2,
			OnClick = function()
				h.invoke("WithdrawDialogue", { dialogueId = sel.id })
			end,
			Parent = bRow,
		})
	elseif sel.status == "InProgress" then
		local r = h.makeRow(actBox, 1, 6)
		if sel.kind == "Repair" then
			local rev = sel.revisedEstimate
			if not rev then
				h.makeBtn({
					Text = "Уточнённая смета (+$25, +60с)",
					Size = UDim2.fromOffset(224, 32),
					Bg = UIKit.Theme.Accent,
					LayoutOrder = 1,
					OnClick = function()
						h.invoke("SendRevisedEstimate", {
							addPrice = 25,
							addSec = 60,
							reason = "Диагностика выявила скрытый дефект узла",
						})
					end,
					Parent = r,
				})
			elseif rev.status == "Waiting" then
				h.makeLbl({
					Text = "Ждём согласия клиента на уточнённую смету…",
					Size = UDim2.new(1, -140, 0, 28),
					Color = UIKit.Theme.Accent,
					Font = UIKit.FontBold,
					TextSize = 12,
					LayoutOrder = 1,
					Parent = r,
				})
			elseif rev.status == "Rejected" then
				h.makeBtn({
					Text = "Вернуть устройство (без штрафа)",
					Size = UDim2.fromOffset(230, 32),
					Bg = UIKit.Theme.Primary,
					LayoutOrder = 1,
					OnClick = function()
						h.invoke("ReturnRepairDevice")
					end,
					Parent = r,
				})
			else
				h.makeLbl({
					Text = "Смета утверждена! Завершите ремонт на верстаке.",
					Size = UDim2.new(1, -140, 0, 28),
					Color = UIKit.Theme.GreenDark,
					Font = UIKit.FontBold,
					TextSize = 12,
					LayoutOrder = 1,
					Parent = r,
				})
			end
		end
		h.makeBtn({
			Text = "На верстак",
			Size = UDim2.fromOffset(118, 32),
			Bg = UIKit.Theme.GreenDark,
			LayoutOrder = 2,
			OnClick = function()
				if h.goWorkbench then h.goWorkbench() end
			end,
			Parent = r,
		})
	else
		h.makeLbl({
			Text = "Диалог завершён (" .. (STATUS_LABELS[sel.status] or sel.status) .. "). Вы можете выбрать новый заказ на Бирже.",
			Size = UDim2.new(1, 0, 1, 0),
			Color = UIKit.Theme.InkMuted,
			TextSize = 12,
			Parent = actBox,
		})
	end
end

return MessagesApp
