local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Registry = Shared:WaitForChild("Registry")
local Boards = require(Registry:WaitForChild("Boards"))
local Components = require(Registry:WaitForChild("Components"))
local UIKit = require(script.Parent:WaitForChild("UIKit"))

local BusinessApp = {}

local subTab = "Finance" -- "Finance" | "Brand" | "Staff" | "Futures" | "Career"
local selectedBoardId = "Powerbank20k"
local draftCompanyName: string? = nil
local draftLineNames: { [string]: string } = {}
local draftTiers: { [string]: string } = {}
local selectedWarrantyId: string? = nil

function BusinessApp.GetViewState(): string
	return string.format("%s:%s:%s", subTab, selectedBoardId, tostring(selectedWarrantyId or ""))
end

local CAT_LABELS = {
	orders = "Заказы / тендеры",
	markets = "Мировые рынки",
	parts = "Закупка деталей",
	rent = "Аренда и щиток",
	rd = "НИОКР (R&D)",
	staff = "Персонал",
	futures = "Фьючерсы и опт",
	tax = "Налоги",
	loan = "Кредиты",
}

local CAT_ORDER = { "orders", "markets", "parts", "rent", "rd", "staff", "futures", "tax", "loan" }

function BusinessApp.Render(body: Frame, st: { [string]: any }, h: { [string]: any })
	local biz = st.business or {}
	local fin = biz.finance or {}
	local brand = biz.brand or {}
	local staff = biz.staff or {}
	local futures = biz.futures or {}
	local career = biz.career or {}

	local badgeStr = string.format(
		"-%d%% · %s",
		career.supplierDiscountPct or 0,
		if career.vipTendersUnlocked then "VIP ✓" else "Стандарт"
	)
	h.makeWebChrome(body, "Business", "office.foundry.local", true, badgeStr, UIKit.Theme.PaperAlt, UIKit.Theme.Ink)

	local topNav = h.makeBox({
		Size = UDim2.new(1, 0, 0, 40),
		Position = UDim2.fromOffset(0, 64),
		Bg = UIKit.Theme.Chrome,
		StrokeCol = UIKit.Theme.BorderPaper,
		Pad = { 10, 5 },
		Parent = body,
	})
	UIKit.MakeList(topNav, 6, Enum.FillDirection.Horizontal).VerticalAlignment = Enum.VerticalAlignment.Center

	local unclaimed = career.unclaimedCount or 0
	local tabs = {
		{ id = "Finance", label = "Финансы" },
		{ id = "Brand", label = "Бренд" },
		{ id = "Staff", label = string.format("Персонал (%d)", biz.hiredCount or 0) },
		{ id = "Futures", label = "Фьючерсы" },
		{ id = "Career", label = if unclaimed > 0 then string.format("Карьера (%d!)", unclaimed) else "Карьера" },
	}
	for idx, t in ipairs(tabs) do
		local active = (subTab == t.id)
		h.makeBtn({
			Name = "BizTab_" .. t.id,
			Text = t.label,
			Size = UDim2.fromOffset(136, 28),
			Bg = if active then UIKit.Theme.Accent elseif (t.id == "Career" and unclaimed > 0) then UIKit.Theme.Primary else UIKit.Theme.Paper,
			Color = if active or (t.id == "Career" and unclaimed > 0) then UIKit.Theme.Text else UIKit.Theme.Ink,
			StrokeCol = UIKit.Theme.BorderPaper,
			TextSize = 12,
			LayoutOrder = idx,
			OnClick = function()
				subTab = t.id
				h.requestRender()
			end,
			Parent = topNav,
		})
	end

	local stage = h.makeBox({
		Size = UDim2.new(1, 0, 1, -104),
		Position = UDim2.fromOffset(0, 104),
		Bg = UIKit.Theme.Paper,
		Pad = 10,
		Parent = body,
	})

	if subTab == "Finance" then
		-- Top KPI Strip
		local inc = fin.incomeTotal or 0
		local exp = fin.expenseTotal or 0
		local taxDue = fin.taxDue or 0
		local overdue = fin.taxOverdueCycles or 0
		local taxFrozen = fin.taxFrozen == true and taxDue > 0
		local kpiH = if overdue > 0 or taxFrozen then 74 else 56
		local bodyTop = kpiH + 8
		local kpi = h.makeBox({
			Size = UDim2.new(1, 0, 0, kpiH),
			Bg = if taxFrozen then Color3.fromRGB(252, 238, 236) else UIKit.Theme.PaperAlt,
			StrokeCol = if taxFrozen then UIKit.Theme.RedDark elseif overdue > 0 then UIKit.Theme.Primary else UIKit.Theme.BorderPaper,
			Pad = { 12, 8 },
			Parent = stage,
		})
		h.makeLbl({
			Text = string.format("Доходы: +%s   ·   Расходы: -%s   ·   Чистый поток: %s%s", UIKit.FormatMoney(inc), UIKit.FormatMoney(exp), if inc >= exp then "+" else "-", UIKit.FormatMoney(math.abs(inc - exp))),
			Size = UDim2.new(0.62, 0, 0, 20),
			Font = UIKit.FontBold,
			TextSize = 12,
			Color = UIKit.Theme.Ink,
			Parent = kpi,
		})
		h.makeLbl({
			Text = string.format("Налогооблагаемый оборот цикла: %s (ставка 6%%)", UIKit.FormatMoney(fin.taxTurnover or 0)),
			Size = UDim2.new(0.62, 0, 0, 16),
			Position = UDim2.fromOffset(0, 22),
			Font = UIKit.FontMono,
			TextSize = 11,
			Color = UIKit.Theme.InkMuted,
			Parent = kpi,
		})
		if overdue > 0 or taxFrozen then
			h.makeLbl({
				Text = if taxFrozen
					then "НАЛОГОВЫЙ АРЕСТ: кредиты и новые рынки заблокированы, таможня -15% выручки!"
					else string.format("ПРОСРОЧКА НАЛОГА (%d ц.): пеня +10%% и -0.12★. Следующий цикл — арест!", overdue),
				Size = UDim2.new(0.68, 0, 0, 16),
				Position = UDim2.fromOffset(0, 40),
				Font = UIKit.FontBold,
				TextSize = 11,
				Color = if taxFrozen then UIKit.Theme.RedDark else UIKit.Theme.Primary,
				Parent = kpi,
			})
		end
		h.makeBtn({
			Name = "PayTaxBtn",
			Text = if taxDue > 0 then ("Оплатить налог " .. UIKit.FormatMoney(taxDue)) else "Налог $0",
			Size = UDim2.fromOffset(186, 32),
			Position = UDim2.new(1, 0, 0.5, 0),
			AnchorPoint = Vector2.new(1, 0.5),
			Bg = if taxDue > 0 and (st.cash or 0) >= taxDue then UIKit.Theme.Primary else UIKit.Theme.Chrome,
			Color = if taxDue > 0 and (st.cash or 0) >= taxDue then UIKit.Theme.Text else UIKit.Theme.InkMuted,
			Disabled = taxDue <= 0 or (st.cash or 0) < taxDue,
			TextSize = 11,
			OnClick = function() h.invoke("PayTax") end,
			Parent = kpi,
		})

		-- Left 50%: Category Breakdown + Loans
		local leftCol = h.makeScrollPane({
			Name = "BizFinanceLeftScroll",
			Size = UDim2.new(0.50, -6, 1, -bodyTop),
			Position = UDim2.fromOffset(0, bodyTop),
			Bg = UIKit.Theme.PaperAlt,
			Pad = 8,
			ListGap = 6,
			Parent = stage,
		})
		h.makeLbl({ Text = "СТРУКТУРА ДВИЖЕНИЯ СРЕДСТВ", Size = UDim2.new(1, 0, 0, 18), Font = UIKit.FontBold, TextSize = 11, Color = UIKit.Theme.Accent, LayoutOrder = 1, Parent = leftCol })
		local totals = fin.totals or {}
		local maxCat = 100
		for _, k in ipairs(CAT_ORDER) do
			if (totals[k] or 0) > maxCat then maxCat = totals[k] end
		end
		for idx, k in ipairs(CAT_ORDER) do
			local val = totals[k] or 0
			local row = h.makeBox({ Size = UDim2.new(1, 0, 0, 24), Bg = UIKit.Theme.Paper, StrokeCol = UIKit.Theme.BorderPaper, Pad = { 6, 3 }, LayoutOrder = idx + 1, Parent = leftCol })
			h.makeLbl({ Text = CAT_LABELS[k] or k, Size = UDim2.new(0.42, 0, 1, 0), TextSize = 11, Color = UIKit.Theme.Ink, Parent = row })
			local track = h.makeBox({ Size = UDim2.new(0.34, 0, 0, 8), Position = UDim2.new(0.43, 0, 0.5, 0), AnchorPoint = Vector2.new(0, 0.5), Bg = UIKit.Theme.Chrome, Parent = row })
			local isInc = (k == "orders" or k == "markets")
			h.makeBox({ Size = UDim2.fromScale(math.clamp(val / maxCat, 0.02, 1), 1), Bg = if isInc then UIKit.Theme.GreenDark else UIKit.Theme.Primary, Parent = track })
			h.makeLbl({ Text = UIKit.FormatMoney(val), Size = UDim2.new(0.21, 0, 1, 0), Position = UDim2.fromScale(1, 0), AnchorPoint = Vector2.new(1, 0), AlignX = Enum.TextXAlignment.Right, Font = UIKit.FontMono, TextSize = 11, Color = UIKit.Theme.Ink, Parent = row })
		end

		h.makeLbl({ Text = "КРЕДИТНАЯ ЛИНИЯ (МАКС. 2 АКТИВНЫХ)", Size = UDim2.new(1, 0, 0, 20), Font = UIKit.FontBold, TextSize = 11, Color = UIKit.Theme.Accent, LayoutOrder = 20, Parent = leftCol })
		for idx, loan in ipairs(fin.loans or {}) do
			local card = h.makeBox({ Size = UDim2.new(1, 0, 0, 56), Bg = Color3.fromRGB(252, 244, 232), StrokeCol = UIKit.Theme.Primary, Pad = 8, LayoutOrder = 20 + idx, Parent = leftCol })
			h.makeLbl({ Text = string.format("%s · Остаток %s (%d плат. по %s)", loan.name, UIKit.FormatMoney(loan.remaining), loan.installmentsLeft, UIKit.FormatMoney(loan.perInstallment)), Size = UDim2.new(1, -110, 0, 36), TextSize = 11, Font = UIKit.FontBold, Color = UIKit.Theme.Ink, Parent = card })
			local canPay = (st.cash or 0) >= (loan.remaining or 0)
			h.makeBtn({
				Text = "Погасить",
				Size = UDim2.fromOffset(96, 28),
				Position = UDim2.new(1, 0, 0.5, 0),
				AnchorPoint = Vector2.new(1, 0.5),
				Bg = if canPay then UIKit.Theme.GreenDark else UIKit.Theme.Chrome,
				Color = if canPay then UIKit.Theme.Text else UIKit.Theme.InkMuted,
				Disabled = not canPay,
				TextSize = 11,
				OnClick = function() h.invoke("RepayLoan", { loanId = loan.id }) end,
				Parent = card,
			})
		end
		for idx, offer in ipairs(biz.loanOffers or {}) do
			local card = h.makeBox({ Size = UDim2.new(1, 0, 0, 52), Bg = UIKit.Theme.Paper, StrokeCol = UIKit.Theme.BorderPaper, Pad = 8, LayoutOrder = 30 + idx, Parent = leftCol })
			h.makeLbl({ Text = string.format("%s · +%s", offer.name, UIKit.FormatMoney(offer.principal)), Size = UDim2.new(1, -110, 0, 18), Font = UIKit.FontBold, TextSize = 12, Color = UIKit.Theme.Ink, Parent = card })
			h.makeLbl({ Text = string.format("Отдать %s (%d× %s) · Рейтинг ≥%.1f★", UIKit.FormatMoney(offer.totalRepay), offer.installments, UIKit.FormatMoney(offer.perInstallment), offer.minRating), Size = UDim2.new(1, -110, 0, 16), Position = UDim2.fromOffset(0, 18), TextSize = 10, Color = UIKit.Theme.InkMuted, Parent = card })
			local eligible = not taxFrozen and #(fin.loans or {}) < 2 and (st.rating or 0) >= offer.minRating
			h.makeBtn({
				Name = "TakeLoan_" .. offer.id,
				Text = if taxFrozen then "Арест" else "Оформить",
				Size = UDim2.fromOffset(96, 28),
				Position = UDim2.new(1, 0, 0.5, 0),
				AnchorPoint = Vector2.new(1, 0.5),
				Bg = if eligible then UIKit.Theme.Accent else UIKit.Theme.Chrome,
				Color = if eligible then UIKit.Theme.Text else UIKit.Theme.InkMuted,
				Disabled = not eligible,
				TextSize = 11,
				OnClick = function() h.invoke("TakeLoan", { offerId = offer.id }) end,
				Parent = card,
			})
		end

		-- Right 50%: Ledger feed
		local rightCol = h.makeScrollPane({
			Name = "BizLedgerScroll",
			Size = UDim2.new(0.50, -6, 1, -bodyTop),
			Position = UDim2.new(1, 0, 0, bodyTop),
			Bg = UIKit.Theme.PaperAlt,
			Pad = 8,
			ListGap = 4,
			Parent = stage,
		})
		rightCol.AnchorPoint = Vector2.new(1, 0)
		h.makeLbl({ Text = "ЖУРНАЛ ОПЕРАЦИЙ (ПОСЛЕДНИЕ 40)", Size = UDim2.new(1, 0, 0, 18), Font = UIKit.FontBold, TextSize = 11, Color = UIKit.Theme.Accent, LayoutOrder = 0, Parent = rightCol })
		local ledger = fin.ledger or {}
		if #ledger == 0 then
			h.makeLbl({ Text = "Пока нет записей. Закупите детали или выполните заказ.", Size = UDim2.new(1, 0, 0, 28), TextSize = 11, Color = UIKit.Theme.InkMuted, LayoutOrder = 1, Parent = rightCol })
		else
			for idx, tx in ipairs(ledger) do
				local isIn = tx.kind == "in"
				local row = h.makeBox({ Size = UDim2.new(1, 0, 0, 28), Bg = UIKit.Theme.Paper, StrokeCol = UIKit.Theme.BorderPaper, Pad = { 8, 4 }, LayoutOrder = idx, Parent = rightCol })
				h.makeLbl({ Text = tx.note or tx.cat, Size = UDim2.new(0.68, 0, 1, 0), TextSize = 11, Color = UIKit.Theme.Ink, Wrap = false, Truncate = true, Parent = row })
				h.makeLbl({ Text = (if isIn then "+" else "-") .. UIKit.FormatMoney(tx.amount), Size = UDim2.new(0.30, 0, 1, 0), Position = UDim2.fromScale(1, 0), AnchorPoint = Vector2.new(1, 0), AlignX = Enum.TextXAlignment.Right, Font = UIKit.FontMono, TextSize = 11, Color = if isIn then UIKit.Theme.GreenDark else UIKit.Theme.Primary, Parent = row })
			end
		end

	elseif subTab == "Brand" then
		local bScroll = h.makeScrollPane({ Name = "BizBrandScroll", Size = UDim2.fromScale(1, 1), Bg = UIKit.Theme.Paper, Pad = 4, ListGap = 10, Parent = stage })
		-- Company Name + Warranty Panel
		local topBox = h.makeBox({ Size = UDim2.new(1, 0, 0, 198), Bg = UIKit.Theme.PaperAlt, StrokeCol = UIKit.Theme.BorderPaper, Pad = 10, LayoutOrder = 1, Parent = bScroll })
		h.makeLbl({ Text = "БРЕНД КОМПАНИИ И ГАРАНТИЯ", Size = UDim2.new(1, 0, 0, 18), Font = UIKit.FontBold, TextSize = 12, Color = UIKit.Theme.Accent, Parent = topBox })
		h.makeLbl({ Text = "Название отображается в рейтингах TechBench и на графиках долей мировых рынков:", Size = UDim2.new(1, 0, 0, 16), Position = UDim2.fromOffset(0, 20), TextSize = 11, Color = UIKit.Theme.InkMuted, Parent = topBox })

		local curCompany = draftCompanyName or brand.companyName or "Foundry Works"
		local nameBox = Instance.new("TextBox")
		nameBox.Name = "CompanyNameInput"
		nameBox.ClearTextOnFocus = false
		nameBox.Text = curCompany
		nameBox.PlaceholderText = "Название бренда (2-24 симв.)"
		nameBox.Font = UIKit.FontBold
		nameBox.TextSize = 13
		nameBox.TextColor3 = UIKit.Theme.Ink
		nameBox.BackgroundColor3 = UIKit.Theme.Paper
		nameBox.BorderSizePixel = 0
		nameBox.Size = UDim2.new(1, -150, 0, 30)
		nameBox.Position = UDim2.fromOffset(0, 40)
		nameBox.TextXAlignment = Enum.TextXAlignment.Left
		nameBox.Parent = topBox
		local nbPad = Instance.new("UIPadding")
		nbPad.PaddingLeft = UDim.new(0, 8)
		nbPad.Parent = nameBox
		local nbStroke = Instance.new("UIStroke")
		nbStroke.Color = UIKit.Theme.BorderPaper
		nbStroke.Parent = nameBox
		nameBox:GetPropertyChangedSignal("Text"):Connect(function()
			draftCompanyName = nameBox.Text
		end)

		local curWarranty = selectedWarrantyId or brand.warrantyId or "standard"
		h.makeBtn({
			Name = "SaveBrandBtn",
			Text = "Сохранить бренд",
			Size = UDim2.fromOffset(138, 30),
			Position = UDim2.new(1, 0, 0, 40),
			AnchorPoint = Vector2.new(1, 0),
			Bg = UIKit.Theme.Primary,
			TextSize = 11,
			OnClick = function()
				h.invoke("SetBrandConfig", { companyName = nameBox.Text, warrantyId = curWarranty })
			end,
			Parent = topBox,
		})

		local wRow = h.makeRow(topBox, 4, 8)
		wRow.Position = UDim2.fromOffset(0, 80)
		wRow.Size = UDim2.new(1, 0, 0, 102)
		for idx, w in ipairs(biz.warranties or {}) do
			local active = (curWarranty == w.id)
			local wCard = h.makeBox({ Size = UDim2.new(0.25, -6, 1, 0), Bg = if active then Color3.fromRGB(217, 238, 222) else UIKit.Theme.Paper, StrokeCol = if active then UIKit.Theme.GreenDark else UIKit.Theme.BorderPaper, Pad = 8, LayoutOrder = idx, Parent = wRow })
			h.makeLbl({ Text = w.name, Size = UDim2.new(1, 0, 0, 18), Font = UIKit.FontBold, TextSize = 11, Color = UIKit.Theme.Ink, Parent = wCard })
			h.makeLbl({ Text = w.desc, Size = UDim2.new(1, 0, 0, 44), Position = UDim2.fromOffset(0, 20), TextSize = 10, Color = UIKit.Theme.InkMuted, Parent = wCard })
			h.makeBtn({
				Text = if active then "Выбрано ✓" else string.format("Выбрать (-$%d/шт.)", w.unitCost),
				Size = UDim2.new(1, 0, 0, 22),
				Position = UDim2.fromScale(0, 1),
				AnchorPoint = Vector2.new(0, 1),
				Bg = if active then UIKit.Theme.GreenDark else UIKit.Theme.Accent,
				TextSize = 10,
				OnClick = function()
					selectedWarrantyId = w.id
					h.invoke("SetBrandConfig", { companyName = nameBox.Text, warrantyId = w.id })
				end,
				Parent = wCard,
			})
		end

		-- Per-board Lineup Cards (Base / Pro / Ultra)
		h.makeLbl({ Text = "КОММЕРЧЕСКИЕ ЛИНЕЙКИ МОДЕЛЕЙ (BASE / PRO / ULTRA)", Size = UDim2.new(1, 0, 0, 20), Font = UIKit.FontBold, TextSize = 12, Color = UIKit.Theme.Accent, LayoutOrder = 2, Parent = bScroll })
		local comp = st.competition or {}
		local bps = comp.blueprints or {}
		for idx, bId in ipairs(Boards.Order) do
			local cfg = Boards.List[bId]
			local bp = bps[bId]
			local line = (brand.lineup and brand.lineup[bId]) or {}
			local curTier = draftTiers[bId] or line.tier or "Base"
			local curModelName = draftLineNames[bId] or line.customName or (cfg.Name:match("^[^%(]+") or cfg.Name)

			local card = h.makeBox({ Size = UDim2.new(1, 0, 0, 82), Bg = UIKit.Theme.PaperAlt, StrokeCol = if bp then UIKit.Theme.BorderPaper else UIKit.Theme.Chrome, Pad = 8, LayoutOrder = 2 + idx, Parent = bScroll })
			h.makeLbl({ Text = string.format("%s · %s", cfg.Name, if bp then string.format("Чертёж %d балла, Gen %d", bp.score or 0, bp.gen or 1) else "Сначала снимите чертёж на верстаке"), Size = UDim2.new(1, 0, 0, 18), Font = UIKit.FontBold, TextSize = 12, Color = if bp then UIKit.Theme.Ink else UIKit.Theme.InkMuted, Parent = card })

			local mBox = Instance.new("TextBox")
			mBox.ClearTextOnFocus = false
			mBox.Text = curModelName
			mBox.Font = UIKit.FontSans
			mBox.TextSize = 12
			mBox.TextColor3 = UIKit.Theme.Ink
			mBox.BackgroundColor3 = UIKit.Theme.Paper
			mBox.BorderSizePixel = 0
			mBox.Size = UDim2.fromOffset(220, 28)
			mBox.Position = UDim2.fromOffset(0, 26)
			mBox.TextXAlignment = Enum.TextXAlignment.Left
			mBox.Parent = card
			local mp = Instance.new("UIPadding"); mp.PaddingLeft = UDim.new(0, 6); mp.Parent = mBox
			local ms = Instance.new("UIStroke"); ms.Color = UIKit.Theme.BorderPaper; ms.Parent = mBox
			mBox:GetPropertyChangedSignal("Text"):Connect(function()
				draftLineNames[bId] = mBox.Text
			end)

			for tIdx, tr in ipairs(biz.tiers or {}) do
				local isCur = (curTier == tr.id)
				local eligible = bp and (bp.score or 0) >= tr.minScore and (bp.gen or 1) >= tr.minGen
				h.makeBtn({
					Text = string.format("%s (x%.2f)", tr.name, tr.priceMult),
					Size = UDim2.fromOffset(102, 28),
					Position = UDim2.fromOffset(230 + (tIdx - 1) * 108, 26),
					Bg = if isCur then UIKit.Theme.GreenDark elseif eligible then UIKit.Theme.Paper else UIKit.Theme.Chrome,
					Color = if isCur then UIKit.Theme.Text elseif eligible then UIKit.Theme.Ink else UIKit.Theme.InkMuted,
					StrokeCol = UIKit.Theme.BorderPaper,
					Disabled = not eligible,
					TextSize = 11,
					OnClick = function()
						draftTiers[bId] = tr.id
						h.invoke("SetLineupTier", { boardId = bId, tierId = tr.id, customName = mBox.Text })
					end,
					Parent = card,
				})
			end
			h.makeBtn({
				Text = "Применить имя",
				Size = UDim2.fromOffset(118, 28),
				Position = UDim2.new(1, 0, 0, 26),
				AnchorPoint = Vector2.new(1, 0),
				Bg = if bp then UIKit.Theme.Accent else UIKit.Theme.Chrome,
				Color = if bp then UIKit.Theme.Text else UIKit.Theme.InkMuted,
				Disabled = not bp,
				TextSize = 11,
				OnClick = function()
					h.invoke("SetLineupTier", { boardId = bId, tierId = curTier, customName = mBox.Text })
				end,
				Parent = card,
			})
		end

	elseif subTab == "Staff" then
		local sScroll = h.makeScrollPane({ Name = "BizStaffScroll", Size = UDim2.fromScale(1, 1), Bg = UIKit.Theme.Paper, Pad = 4, ListGap = 10, Parent = stage })
		local cfgBox = h.makeBox({ Size = UDim2.new(1, 0, 0, 76), Bg = UIKit.Theme.PaperAlt, StrokeCol = UIKit.Theme.BorderPaper, Pad = 10, LayoutOrder = 1, Parent = sScroll })
		local resVal = staff.reserveCash or 250
		local metrics = biz.staffMetrics or {}
		local totalStaff = metrics.totalStaff or biz.hiredCount or 0
		local totalPayroll = metrics.totalPayroll or 0
		local activeMkts = metrics.activeMarkets or 0
		h.makeLbl({
			Text = string.format("ШТАТ: %d чел. · ФОТ: $%d/2м · Активных рынков: %d · Резерв: %s%s", totalStaff, totalPayroll, activeMkts, UIKit.FormatMoney(resVal), if staff.salaryPaused then " · ПАУЗА (ЗП!)" else ""),
			Size = UDim2.new(1, -172, 0, 20),
			Font = UIKit.FontBold,
			TextSize = 12,
			Color = if staff.salaryPaused then UIKit.Theme.Primary else UIKit.Theme.Ink,
			Parent = cfgBox,
		})
		local shiftLbl = h.makeLbl({
			Text = "",
			Size = UDim2.fromOffset(164, 18),
			Position = UDim2.fromScale(1, 0),
			AnchorPoint = Vector2.new(1, 0),
			AlignX = Enum.TextXAlignment.Right,
			Font = UIKit.FontMono,
			TextSize = 11,
			Color = UIKit.Theme.Accent,
			Parent = cfgBox,
		})
		h.registerLiveTimer(shiftLbl, staff.nextAutoAt or os.time(), "Смена через: ", "", UIKit.Theme.Accent, UIKit.Theme.GreenDark)

		local cRow = h.makeRow(cfgBox, 2, 6)
		cRow.Position = UDim2.fromOffset(0, 28)
		cRow.Size = UDim2.new(1, 0, 0, 28)
		for idx, amt in ipairs({ 0, 150, 250, 500 }) do
			h.makeBtn({
				Text = "Резерв $" .. amt,
				Size = UDim2.fromOffset(82, 28),
				Bg = if resVal == amt then UIKit.Theme.Accent else UIKit.Theme.Paper,
				Color = if resVal == amt then UIKit.Theme.Text else UIKit.Theme.Ink,
				StrokeCol = UIKit.Theme.BorderPaper,
				TextSize = 11,
				LayoutOrder = idx,
				OnClick = function() h.invoke("ConfigStaff", { reserveCash = amt }) end,
				Parent = cRow,
			})
		end
		local sOn = staff.smdAutoEnabled ~= false
		h.makeBtn({
			Text = if sOn then "SMD: ВКЛ" else "SMD: ВЫКЛ",
			Size = UDim2.fromOffset(106, 28),
			Bg = if sOn then UIKit.Theme.GreenDark else UIKit.Theme.Chrome,
			Color = if sOn then UIKit.Theme.Text else UIKit.Theme.InkMuted,
			TextSize = 11,
			LayoutOrder = 5,
			OnClick = function() h.invoke("ConfigStaff", { smdAutoEnabled = not sOn }) end,
			Parent = cRow,
		})
		h.makeBtn({
			Name = "RunStaffNowBtn",
			Text = "Запустить смену",
			Size = UDim2.fromOffset(142, 28),
			Bg = if totalStaff > 0 then UIKit.Theme.Primary else UIKit.Theme.Chrome,
			Color = if totalStaff > 0 then UIKit.Theme.Text else UIKit.Theme.InkMuted,
			Disabled = totalStaff == 0,
			TextSize = 11,
			LayoutOrder = 6,
			OnClick = function() h.invoke("RunStaffNow") end,
			Parent = cRow,
		})

		local roleMetrics = metrics.roleMetrics or {}
		local lastStatus = staff.lastStatus or {}
		for idx, role in ipairs(biz.staffRoles or {}) do
			local rm = roleMetrics[role.id] or {}
			local cnt = rm.count or (if staff.hired and staff.hired[role.id] then 1 else 0)
			local isHired = cnt > 0
			local nextCost = rm.nextHireCost or role.hireCost
			local rolePayroll = rm.rolePayroll or (cnt * role.salary)
			local loadPct = rm.loadPct or 0
			local overloaded = rm.overloaded == true
			local loadLabel = rm.loadLabel or (if isHired then "Загрузка в норме" else "Не нанят")

			local borderCol = if overloaded then UIKit.Theme.Primary elseif isHired then UIKit.Theme.GreenDark else UIKit.Theme.BorderPaper
			local card = h.makeBox({ Size = UDim2.new(1, 0, 0, 136), Bg = UIKit.Theme.PaperAlt, StrokeCol = borderCol, Pad = 12, LayoutOrder = idx + 1, Parent = sScroll })
			local headTxt = if isHired
				then string.format("%s ×%d · ФОТ $%d/2м ($%d/чел.)", role.name, cnt, rolePayroll, role.salary)
				else string.format("%s · %s · От %s · Зарплата $%d/2м", role.name, role.reqText, UIKit.FormatMoney(nextCost), role.salary)
			h.makeLbl({ Text = headTxt, Size = UDim2.new(1, -162, 0, 20), Font = UIKit.FontBold, TextSize = 12, Color = if overloaded then UIKit.Theme.Primary elseif isHired then UIKit.Theme.GreenDark else UIKit.Theme.Ink, Parent = card })
			h.makeLbl({ Text = role.desc, Size = UDim2.new(1, -162, 0, 32), Position = UDim2.fromOffset(0, 22), TextSize = 11, Color = UIKit.Theme.InkMuted, Parent = card })

			-- Workload Progress Bar
			local track = h.makeBox({ Size = UDim2.new(1, -162, 0, 10), Position = UDim2.fromOffset(0, 58), Bg = UIKit.Theme.Chrome, StrokeCol = UIKit.Theme.BorderPaper, Parent = card })
			local barCol = if overloaded then UIKit.Theme.Primary elseif loadPct >= 86 then (UIKit.Theme.Amber or UIKit.Theme.Primary) else UIKit.Theme.GreenDark
			h.makeBox({ Size = UDim2.fromScale(if isHired then math.clamp(loadPct / 100, 0.04, 1) else 0, 1), Bg = barCol, Parent = track })
			h.makeLbl({
				Text = loadLabel,
				Size = UDim2.new(1, -162, 0, 16),
				Position = UDim2.fromOffset(0, 71),
				Font = UIKit.FontMono,
				TextSize = 10,
				Color = if overloaded then UIKit.Theme.Primary else UIKit.Theme.Ink,
				Parent = card,
			})

			h.makeLbl({
				Text = if isHired then ("Статус: " .. tostring(lastStatus[role.id] or "Ожидание первой смены...")) else "Статус: не нанят — нажмите «Нанять +1» справа.",
				Size = UDim2.new(1, -162, 0, 24),
				Position = UDim2.fromOffset(0, 90),
				Font = UIKit.FontMono,
				TextSize = 11,
				Color = if isHired then UIKit.Theme.Accent else UIKit.Theme.InkMuted,
				Parent = card,
			})

			local canHire = (st.cash or 0) >= nextCost
			h.makeBtn({
				Name = "HireStaff_" .. role.id,
				Text = string.format("Нанять +1 · %s", UIKit.FormatMoney(nextCost)),
				Size = UDim2.fromOffset(148, 34),
				Position = UDim2.new(1, 0, 0, 12),
				AnchorPoint = Vector2.new(1, 0),
				Bg = if canHire then UIKit.Theme.Primary else UIKit.Theme.Chrome,
				Color = if canHire then UIKit.Theme.Text else UIKit.Theme.InkMuted,
				Disabled = not canHire,
				TextSize = 11,
				OnClick = function() h.invoke("HireStaff", { roleId = role.id }) end,
				Parent = card,
			})
			h.makeBtn({
				Name = "FireStaff_" .. role.id,
				Text = if isHired then string.format("Уволить −1 (%d)", cnt) else "Уволить −1",
				Size = UDim2.fromOffset(148, 30),
				Position = UDim2.new(1, 0, 0, 56),
				AnchorPoint = Vector2.new(1, 0),
				Bg = if isHired then UIKit.Theme.RedDark else UIKit.Theme.Chrome,
				Color = if isHired then UIKit.Theme.Text else UIKit.Theme.InkMuted,
				Disabled = not isHired,
				TextSize = 11,
				OnClick = function() h.invoke("FireStaff", { roleId = role.id }) end,
				Parent = card,
			})
		end

	elseif subTab == "Futures" then
		-- Top active locks / deliveries banner
		local activeBox = h.makeScrollPane({ Name = "FuturesActiveScroll", Size = UDim2.new(1, 0, 0, 108), Bg = UIKit.Theme.PaperAlt, Pad = 8, ListGap = 5, Parent = stage })
		local locks = futures.priceLocks or {}
		local wholesale = futures.wholesaleOrders or {}
		local cnt = 0
		for itemId, lock in pairs(locks) do
			cnt += 1
			local row = h.makeBox({ Size = UDim2.new(1, 0, 0, 24), Bg = Color3.fromRGB(217, 238, 222), StrokeCol = UIKit.Theme.GreenDark, Pad = { 8, 3 }, LayoutOrder = cnt, Parent = activeBox })
			local lbl = h.makeLbl({ Text = "", Size = UDim2.fromScale(1, 1), Font = UIKit.FontMono, TextSize = 11, Color = UIKit.Theme.GreenDark, Parent = row })
			h.registerLiveTimer(lbl, lock.expiresAt, string.format("ФИКС %s: $%d · Осталось ", lock.name or itemId, lock.lockedPrice or 0), "", UIKit.Theme.GreenDark, UIKit.Theme.Primary)
		end
		for _, wo in ipairs(wholesale) do
			cnt += 1
			local row = h.makeBox({ Size = UDim2.new(1, 0, 0, 24), Bg = UIKit.Theme.Paper, StrokeCol = UIKit.Theme.Accent, Pad = { 8, 3 }, LayoutOrder = cnt, Parent = activeBox })
			local lbl = h.makeLbl({ Text = "", Size = UDim2.fromScale(1, 1), Font = UIKit.FontMono, TextSize = 11, Color = UIKit.Theme.Accent, Parent = row })
			h.registerLiveTimer(lbl, wo.deliverAt, string.format("ОПТ В ПУТИ: %d× %s ($%d/шт.) · Прибытие через ", wo.qty, wo.name or wo.itemId, wo.unitPrice), "", UIKit.Theme.Accent, UIKit.Theme.GreenDark)
		end
		if cnt == 0 then
			h.makeLbl({ Text = "Нет активных фьючерсов и оптовых поставок. Фиксируйте цену перед дефицитом или заказывайте оптом -22%!", Size = UDim2.new(1, 0, 0, 32), TextSize = 11, Color = UIKit.Theme.InkMuted, Parent = activeBox })
		end

		local fScroll = h.makeScrollPane({ Name = "FuturesCatalogScroll", Size = UDim2.new(1, 0, 1, -116), Position = UDim2.fromOffset(0, 116), Bg = UIKit.Theme.Paper, Pad = 4, ListGap = 6, Parent = stage })
		local mktParts = (st.market and st.market.Parts) or {}
		local disc = career.supplierDiscountPct or 0
		for idx, itemId in ipairs(Components.Order) do
			local cfg = Components.List[itemId]
			local mp = mktParts[itemId] or {}
			local shopPrice = mp.ShopPrice or (cfg and cfg.BasePrice or 10)
			local fee = math.max(12, math.round(shopPrice * 2.5))
			local wholesaleUnit = math.max(1, math.round(shopPrice * 0.78 * (1 - disc / 100)))
			local locked = locks[itemId]
			local row = h.makeBox({ Size = UDim2.new(1, 0, 0, 44), Bg = UIKit.Theme.PaperAlt, StrokeCol = if locked then UIKit.Theme.GreenDark else UIKit.Theme.BorderPaper, Pad = { 10, 6 }, LayoutOrder = idx, Parent = fScroll })
			h.makeLbl({ Text = string.format("%s · Биржа %s · %s", cfg.ShortName or itemId, UIKit.FormatMoney(shopPrice), if locked then ("Фикс $" .. tostring(locked.lockedPrice)) else string.format("Опт $%d/шт.", wholesaleUnit)), Size = UDim2.new(1, -370, 1, 0), Font = UIKit.FontBold, TextSize = 11, Color = UIKit.Theme.Ink, Parent = row })
			h.makeBtn({
				Name = "Lock_" .. itemId,
				Text = "Фикс 5м (" .. UIKit.FormatMoney(fee) .. ")",
				Size = UDim2.fromOffset(124, 28),
				Position = UDim2.new(1, -238, 0.5, 0),
				AnchorPoint = Vector2.new(1, 0.5),
				Bg = if (st.cash or 0) >= fee then UIKit.Theme.Accent else UIKit.Theme.Chrome,
				Color = if (st.cash or 0) >= fee then UIKit.Theme.Text else UIKit.Theme.InkMuted,
				Disabled = (st.cash or 0) < fee,
				TextSize = 10,
				OnClick = function() h.invoke("LockFuturePrice", { itemId = itemId }) end,
				Parent = row,
			})
			h.makeBtn({
				Text = "Опт ×5 (" .. UIKit.FormatMoney(wholesaleUnit * 5) .. ")",
				Size = UDim2.fromOffset(112, 28),
				Position = UDim2.new(1, -120, 0.5, 0),
				AnchorPoint = Vector2.new(1, 0.5),
				Bg = if (st.cash or 0) >= (wholesaleUnit * 5) then UIKit.Theme.Primary else UIKit.Theme.Chrome,
				Color = if (st.cash or 0) >= (wholesaleUnit * 5) then UIKit.Theme.Text else UIKit.Theme.InkMuted,
				Disabled = (st.cash or 0) < (wholesaleUnit * 5),
				TextSize = 10,
				OnClick = function() h.invoke("OrderWholesale", { itemId = itemId, qty = 5 }) end,
				Parent = row,
			})
			h.makeBtn({
				Text = "Опт ×10 (" .. UIKit.FormatMoney(wholesaleUnit * 10) .. ")",
				Size = UDim2.fromOffset(114, 28),
				Position = UDim2.new(1, 0, 0.5, 0),
				AnchorPoint = Vector2.new(1, 0.5),
				Bg = if (st.cash or 0) >= (wholesaleUnit * 10) then UIKit.Theme.GreenDark else UIKit.Theme.Chrome,
				Color = if (st.cash or 0) >= (wholesaleUnit * 10) then UIKit.Theme.Text else UIKit.Theme.InkMuted,
				Disabled = (st.cash or 0) < (wholesaleUnit * 10),
				TextSize = 10,
				OnClick = function() h.invoke("OrderWholesale", { itemId = itemId, qty = 10 }) end,
				Parent = row,
			})
		end

	elseif subTab == "Career" then
		local banner = h.makeBox({ Size = UDim2.new(1, 0, 0, 44), Bg = UIKit.Theme.PaperAlt, StrokeCol = UIKit.Theme.BorderPaper, Pad = { 12, 8 }, Parent = stage })
		h.makeLbl({ Text = string.format("КАРЬЕРА И ВЕХИ · Скидка у поставщиков: -%d%% (макс. 12%%) · VIP-тендеры: %s", career.supplierDiscountPct or 0, if career.vipTendersUnlocked then "ОТКРЫТЫ ✓" else "выполните профильное достижение"), Size = UDim2.fromScale(1, 1), Font = UIKit.FontBold, TextSize = 12, Color = UIKit.Theme.Ink, Parent = banner })

		local cScroll = h.makeScrollPane({ Name = "CareerAchScroll", Size = UDim2.new(1, 0, 1, -52), Position = UDim2.fromOffset(0, 52), Bg = UIKit.Theme.Paper, Pad = 4, ListGap = 8, Parent = stage })
		local unl = career.unlocked or {}
		local clm = career.claimed or {}
		local prog = career.progress or {}
		for idx, ach in ipairs(biz.achievements or {}) do
			local isUnlocked = unl[ach.id] == true
			local isClaimed = clm[ach.id] == true
			local curP = prog[ach.id] or 0
			local card = h.makeBox({
				Size = UDim2.new(1, 0, 0, 74),
				Bg = if isClaimed then Color3.fromRGB(217, 238, 222) elseif isUnlocked then Color3.fromRGB(252, 244, 232) else UIKit.Theme.PaperAlt,
				StrokeCol = if isClaimed then UIKit.Theme.GreenDark elseif isUnlocked then UIKit.Theme.Primary else UIKit.Theme.BorderPaper,
				Pad = 10,
				LayoutOrder = idx,
				Parent = cScroll,
			})
			local rewardParts = {}
			if ach.cashReward > 0 then table.insert(rewardParts, "+" .. UIKit.FormatMoney(ach.cashReward)) end
			if ach.ratingReward > 0 then table.insert(rewardParts, string.format("+%.2f★", ach.ratingReward)) end
			if ach.discountPct > 0 then table.insert(rewardParts, string.format("-%d%% детали", ach.discountPct)) end
			if ach.unlockVip then table.insert(rewardParts, "VIP-тендеры") end

			h.makeLbl({ Text = string.format("%s (%d / %d)", ach.name, curP, ach.target), Size = UDim2.new(1, -172, 0, 18), Font = UIKit.FontBold, TextSize = 12, Color = UIKit.Theme.Ink, Parent = card })
			h.makeLbl({ Text = ach.desc .. "  ·  Награда: " .. table.concat(rewardParts, ", "), Size = UDim2.new(1, -172, 0, 28), Position = UDim2.fromOffset(0, 22), TextSize = 11, Color = UIKit.Theme.InkMuted, Parent = card })

			local canClaim = isUnlocked and not isClaimed
			h.makeBtn({
				Name = "Claim_" .. ach.id,
				Text = if isClaimed then "Получено ✓" elseif canClaim then "Забрать награду" else "В процессе",
				Size = UDim2.fromOffset(156, 32),
				Position = UDim2.new(1, 0, 0.5, 0),
				AnchorPoint = Vector2.new(1, 0.5),
				Bg = if isClaimed then UIKit.Theme.GreenDark elseif canClaim then UIKit.Theme.Primary else UIKit.Theme.Chrome,
				Color = if isClaimed or canClaim then UIKit.Theme.Text else UIKit.Theme.InkMuted,
				Disabled = not canClaim,
				TextSize = 11,
				OnClick = function() h.invoke("ClaimAchievement", { achId = ach.id }) end,
				Parent = card,
			})
		end
	end
end

return BusinessApp
