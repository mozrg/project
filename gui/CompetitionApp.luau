local UserInputService = game:GetService("UserInputService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Registry = Shared:WaitForChild("Registry")
local Boards = require(Registry:WaitForChild("Boards"))
local WorldMarkets = require(Registry:WaitForChild("WorldMarkets"))
local UIKit = require(script.Parent:WaitForChild("UIKit"))

local CompetitionApp = {}

local subTab = "Bench" -- "Bench" | "Tenders" | "Markets" | "RD"
local benchBoardId = "Powerbank20k"
local regionFilter = "Home"
local selectedSubId = "LocalCity"
local marketsViewMode = "Map" -- "Map" | "List"
local marketBoardPick: { [string]: string } = {}
local selectedNodeId = "rnd_lab"
local rdSubMode = "Tree" -- "Tree" | "Complexes" | "Endless" | "Blueprints"
local newsLogExpanded = false
local panX = 12
local panY = 30
local zoomScale = 0.72

function CompetitionApp.GetViewState(): string
	return string.format("%s:%s:%s:%s:%s:%s:%s:%s", subTab, benchBoardId, regionFilter, selectedSubId, marketsViewMode, selectedNodeId, rdSubMode, tostring(newsLogExpanded))
end

local function formatEffects(fx: { [string]: any }?): string
	if not fx then return "—" end
	local parts = {}
	if fx.perf and fx.perf ~= 0 then table.insert(parts, string.format("+%d Perf", fx.perf)) end
	if fx.temp and fx.temp ~= 0 then table.insert(parts, string.format("%d°C нагрев", fx.temp)) end
	if fx.eff and fx.eff ~= 0 then table.insert(parts, string.format("+%d%% КПД", fx.eff)) end
	if fx.noise and fx.noise ~= 0 then table.insert(parts, string.format("%d дБ шум", fx.noise)) end
	if fx.costRed and fx.costRed ~= 0 then table.insert(parts, string.format("-%d%% себест.", math.round(fx.costRed * 100))) end
	if fx.batchCap and fx.batchCap > 0 then table.insert(parts, string.format("Партии до %d шт.", fx.batchCap)) end
	return if #parts > 0 then table.concat(parts, " · ") else "Базовый доступ"
end

function CompetitionApp.Render(body: Frame, st: { [string]: any }, h: { [string]: any })
	local comp = st.competition or {}
	local genLv = comp.genLevel or 1
	h.makeWebChrome(
		body,
		"GlobalTech",
		"global.foundry.local",
		true,
		string.format("Gen %d · Чертежей %d", genLv, (function()
			local n = 0
			for _ in pairs(comp.blueprints or {}) do n += 1 end
			return n
		end)()),
		UIKit.Theme.PaperAlt,
		UIKit.Theme.Ink
	)

	local topNav = h.makeBox({
		Size = UDim2.new(1, 0, 0, 40),
		Position = UDim2.fromOffset(0, 64),
		Bg = UIKit.Theme.Chrome,
		StrokeCol = UIKit.Theme.BorderPaper,
		Pad = { 10, 5 },
		Parent = body,
	})
	UIKit.MakeList(topNav, 6, Enum.FillDirection.Horizontal).VerticalAlignment = Enum.VerticalAlignment.Center

	local tabs = {
		{ id = "Bench", label = "TechBench" },
		{ id = "Tenders", label = "Тендеры" },
		{ id = "Markets", label = "Мировые рынки" },
		{ id = "RD", label = "R&D и Чертежи" },
	}
	for idx, t in ipairs(tabs) do
		local active = (subTab == t.id)
		h.makeBtn({
			Name = "GlobalTab_" .. t.id,
			Text = t.label,
			Size = UDim2.fromOffset(138, 28),
			Bg = if active then UIKit.Theme.Accent else UIKit.Theme.Paper,
			Color = if active then UIKit.Theme.Text else UIKit.Theme.Ink,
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

	if subTab == "Bench" then
		local filterBar = h.makeRow(stage, 1, 5)
		for idx, bId in ipairs(Boards.Order) do
			local cfg = Boards.List[bId]
			local active = (benchBoardId == bId)
			h.makeBtn({
				Text = cfg and cfg.Name:match("^[^%(]+") or bId,
				Size = UDim2.fromOffset(0, 26),
				AutomaticSize = Enum.AutomaticSize.X,
				PadX = 10,
				Bg = if active then UIKit.Theme.Primary else UIKit.Theme.PaperAlt,
				Color = if active then UIKit.Theme.Text else UIKit.Theme.Ink,
				StrokeCol = UIKit.Theme.BorderPaper,
				TextSize = 11,
				LayoutOrder = idx,
				OnClick = function()
					benchBoardId = bId
					h.requestRender()
				end,
				Parent = filterBar,
			})
		end

		local bp = comp.blueprints and comp.blueprints[benchBoardId]
		local lb = (comp.benchBoards and comp.benchBoards[benchBoardId]) or {}
		local playerRow = nil
		for _, r in ipairs(lb) do
			if r.isPlayer then
				playerRow = r
				break
			end
		end
		local bpOutdated = bp ~= nil and (bp.gen or 1) < genLv
		local alreadySynced = bp ~= nil and playerRow ~= nil and playerRow.perfIndex == bp.perfIndex and (playerRow.gen or 1) == (bp.gen or 1)
		local canSubmit = bp ~= nil and (not alreadySynced)

		local statusBar = h.makeBox({
			Size = UDim2.new(1, 0, 0, 44),
			Position = UDim2.fromOffset(0, 34),
			Bg = UIKit.Theme.PaperAlt,
			StrokeCol = if bpOutdated then UIKit.Theme.Primary else UIKit.Theme.BorderPaper,
			Pad = { 10, 6 },
			Parent = stage,
		})
		h.makeLbl({
			Text = if not bp
				then "Чертёж ещё не снят: соберите и успешно проверьте это устройство на ЛБП!"
				elseif bpOutdated
				then string.format("Чертёж Gen %d устарел (доступен Gen %d) · %d Perf — спаяйте новый прототип!", bp.gen or 1, genLv, bp.perfIndex or 0)
				else string.format("Ваш чертёж: %d Perf · %d°C · %d дБ · КПД %d%% (Gen %d)", bp.perfIndex or 0, bp.tempC or 0, bp.noiseDb or 0, bp.efficiencyPct or 0, bp.gen or 1),
			Size = UDim2.new(1, -196, 1, 0),
			Color = if not bp then UIKit.Theme.InkMuted elseif bpOutdated then UIKit.Theme.Primary else UIKit.Theme.Ink,
			Font = UIKit.FontBold,
			TextSize = 11,
			Parent = statusBar,
		})
		h.makeBtn({
			Text = if alreadySynced then "Уже на стенде" else "Отправить в TechBench",
			Size = UDim2.fromOffset(182, 30),
			Position = UDim2.new(1, 0, 0.5, 0),
			AnchorPoint = Vector2.new(1, 0.5),
			Bg = if canSubmit then UIKit.Theme.GreenDark else UIKit.Theme.Chrome,
			Color = if canSubmit then UIKit.Theme.Text else UIKit.Theme.InkMuted,
			Disabled = not canSubmit,
			TextSize = 11,
			OnClick = function()
				h.invoke("SubmitTechBench", { boardId = benchBoardId })
			end,
			Parent = statusBar,
		})

		local tableScroll = h.makeScrollPane({
			Name = "TechBenchScroll",
			Size = UDim2.new(1, 0, 1, -86),
			Position = UDim2.fromOffset(0, 86),
			Bg = UIKit.Theme.PaperAlt,
			Pad = 8,
			ListGap = 5,
			Parent = stage,
		})
		local hdr = h.makeBox({ Size = UDim2.new(1, 0, 0, 22), Bg = UIKit.Theme.Chrome, Pad = { 8, 2 }, LayoutOrder = 0, Parent = tableScroll })
		h.makeLbl({ Text = "#", Size = UDim2.new(0.08, 0, 1, 0), Font = UIKit.FontBold, Color = UIKit.Theme.Ink, Parent = hdr })
		h.makeLbl({ Text = "Бренд", Size = UDim2.new(0.36, 0, 1, 0), Position = UDim2.fromScale(0.08, 0), Font = UIKit.FontBold, Color = UIKit.Theme.Ink, Parent = hdr })
		h.makeLbl({ Text = "Gen", Size = UDim2.new(0.12, 0, 1, 0), Position = UDim2.fromScale(0.44, 0), Font = UIKit.FontBold, Color = UIKit.Theme.Ink, Parent = hdr })
		h.makeLbl({ Text = "Perf", Size = UDim2.new(0.14, 0, 1, 0), Position = UDim2.fromScale(0.56, 0), Font = UIKit.FontBold, Color = UIKit.Theme.Ink, Parent = hdr })
		h.makeLbl({ Text = "Темп.", Size = UDim2.new(0.14, 0, 1, 0), Position = UDim2.fromScale(0.70, 0), Font = UIKit.FontBold, Color = UIKit.Theme.Ink, Parent = hdr })
		h.makeLbl({ Text = "КПД", Size = UDim2.new(0.16, 0, 1, 0), Position = UDim2.fromScale(0.84, 0), AlignX = Enum.TextXAlignment.Right, Font = UIKit.FontBold, Color = UIKit.Theme.Ink, Parent = hdr })

		for idx, row in ipairs(lb) do
			local card = h.makeBox({
				Size = UDim2.new(1, 0, 0, 32),
				Bg = if row.isPlayer then Color3.fromRGB(217, 238, 222) else UIKit.Theme.Paper,
				StrokeCol = if row.isPlayer then UIKit.Theme.GreenDark else UIKit.Theme.BorderPaper,
				Pad = { 8, 4 },
				LayoutOrder = idx,
				Parent = tableScroll,
			})
			h.makeLbl({ Text = "#" .. tostring(row.rank or idx), Size = UDim2.new(0.08, 0, 1, 0), Font = UIKit.FontMono, Color = UIKit.Theme.Ink, Parent = card })
			h.makeLbl({ Text = row.brand or "?", Size = UDim2.new(0.36, 0, 1, 0), Position = UDim2.fromScale(0.08, 0), Font = if row.isPlayer then UIKit.FontBold else UIKit.FontSans, Color = UIKit.Theme.Ink, Parent = card })
			h.makeLbl({ Text = "Gen " .. tostring(row.gen or 1), Size = UDim2.new(0.12, 0, 1, 0), Position = UDim2.fromScale(0.44, 0), Font = UIKit.FontMono, Color = UIKit.Theme.InkMuted, Parent = card })
			h.makeLbl({ Text = tostring(row.perfIndex or 0), Size = UDim2.new(0.14, 0, 1, 0), Position = UDim2.fromScale(0.56, 0), Font = UIKit.FontMono, Color = UIKit.Theme.Accent, Parent = card })
			h.makeLbl({ Text = tostring(row.tempC or 0) .. "°C", Size = UDim2.new(0.14, 0, 1, 0), Position = UDim2.fromScale(0.70, 0), Font = UIKit.FontMono, Color = UIKit.Theme.Ink, Parent = card })
			h.makeLbl({ Text = tostring(row.efficiencyPct or 0) .. "%", Size = UDim2.new(0.16, 0, 1, 0), Position = UDim2.fromScale(0.84, 0), AlignX = Enum.TextXAlignment.Right, Font = UIKit.FontMono, Color = UIKit.Theme.GreenDark, Parent = card })
		end

	elseif subTab == "Tenders" then
		local tScroll = h.makeScrollPane({
			Name = "TendersScroll",
			Size = UDim2.fromScale(1, 1),
			Bg = UIKit.Theme.Paper,
			Pad = 4,
			ListGap = 10,
			Parent = stage,
		})
		for idx, t in ipairs(comp.tenders or {}) do
			local bp = comp.blueprints and comp.blueprints[t.boardId]
			local meets = bp and (bp.tempC <= t.maxTempC) and (bp.noiseDb <= t.maxNoiseDb) and (bp.score >= t.minScore) and (bp.efficiencyPct >= t.minEff)
			local plan = comp.tenderPlans and comp.tenderPlans[t.id]
			local canSubmit = bp ~= nil and meets == true and (not plan or plan.canFulfill == true)
			local card = h.makeBox({
				Size = UDim2.new(1, 0, 0, 150),
				Bg = if t.isVip then Color3.fromRGB(252, 244, 232) else UIKit.Theme.PaperAlt,
				StrokeCol = if canSubmit then UIKit.Theme.GreenDark elseif t.isVip then UIKit.Theme.Primary else UIKit.Theme.BorderPaper,
				Pad = 10,
				LayoutOrder = idx,
				Parent = tScroll,
			})
			h.makeLbl({
				Text = string.format("%s · %d× %s", t.client, t.qty or 1, t.boardName),
				Size = UDim2.new(0.70, 0, 0, 20),
				Font = UIKit.FontBold,
				TextSize = 14,
				Color = if t.isVip then UIKit.Theme.Primary else UIKit.Theme.Ink,
				Parent = card,
			})
			h.makeLbl({
				Text = "Бюджет: " .. UIKit.FormatMoney(t.maxBudget) .. (if t.isVip then " (+$200 VIP)" else ""),
				Size = UDim2.new(0.28, 0, 0, 20),
				Position = UDim2.fromScale(1, 0),
				AnchorPoint = Vector2.new(1, 0),
				AlignX = Enum.TextXAlignment.Right,
				Font = UIKit.FontMono,
				TextSize = 13,
				Color = UIKit.Theme.GreenDark,
				Parent = card,
			})
			h.makeLbl({
				Text = string.format("Требования ТЗ: макс %d°C · макс %d дБ · оценка ≥%d · КПД ≥%d%% · Лидер торгов: %s (%d)", t.maxTempC, t.maxNoiseDb, t.minScore, t.minEff, t.npcBrand or "NPC", t.npcScore or 180),
				Size = UDim2.new(1, 0, 0, 32),
				Position = UDim2.fromOffset(0, 24),
				Color = UIKit.Theme.InkMuted,
				TextSize = 12,
				Parent = card,
			})
			h.makeLbl({
				Text = if not bp then "Нет чертежа этого устройства (проведите тест ЛБП)" elseif meets then string.format("Ваш чертёж проходит ТЗ (%d°C, %d дБ, КПД %d%%, Perf %d)", bp.tempC, bp.noiseDb, bp.efficiencyPct, bp.perfIndex) else string.format("Не проходит ТЗ: сейчас %d°C / %d дБ / КПД %d%% / оценка %d", bp.tempC, bp.noiseDb, bp.efficiencyPct, bp.score),
				Size = UDim2.new(1, 0, 0, 16),
				Position = UDim2.fromOffset(0, 58),
				Color = if meets then UIKit.Theme.GreenDark else UIKit.Theme.Primary,
				Font = UIKit.FontBold,
				TextSize = 11,
				Parent = card,
			})
			local fulfillTxt = "Проверка склада..."
			local fulfillCol = UIKit.Theme.InkMuted
			if plan then
				if (plan.shortfall or 0) == 0 then
					fulfillTxt = string.format("Поставка: склад %d/%d шт. (готово к отгрузке)", plan.stockAvail or 0, t.qty or 1)
					fulfillCol = UIKit.Theme.GreenDark
				elseif plan.hasFactory then
					fulfillTxt = string.format(
						"Поставка: склад %d шт. + фабрика %d шт. (-%s, $%d/шт.)%s",
						plan.usedStock or 0,
						plan.shortfall or 0,
						UIKit.FormatMoney(plan.factoryCost or 0),
						plan.factoryUnitCost or 0,
						if plan.canFulfill then "" else " — не хватает кассы!"
					)
					fulfillCol = if plan.canFulfill then UIKit.Theme.Accent else UIKit.Theme.RedDark
				else
					fulfillTxt = string.format("Поставка: склад %d/%d шт. — соберите партию вручную или R&D «Автолиния SMD»", plan.stockAvail or 0, t.qty or 1)
					fulfillCol = UIKit.Theme.RedDark
				end
			end
			h.makeLbl({
				Text = fulfillTxt,
				Size = UDim2.new(1, 0, 0, 16),
				Position = UDim2.fromOffset(0, 76),
				Font = UIKit.FontMono,
				TextSize = 11,
				Color = fulfillCol,
				Parent = card,
			})
			local bRow = h.makeRow(card, 4, 6)
			bRow.Position = UDim2.fromOffset(0, 98)
			h.makeBtn({
				Text = "Заявка -10% цены (" .. UIKit.FormatMoney(math.round((t.maxBudget or 0) * 0.9)) .. ")",
				Size = UDim2.fromOffset(224, 28),
				Bg = if canSubmit then UIKit.Theme.Primary else UIKit.Theme.Chrome,
				Color = if canSubmit then UIKit.Theme.Text else UIKit.Theme.InkMuted,
				Disabled = not canSubmit,
				TextSize = 11,
				LayoutOrder = 1,
				OnClick = function() h.invoke("SubmitTenderBid", { tenderId = t.id, priceTier = "aggressive" }) end,
				Parent = bRow,
			})
			h.makeBtn({
				Text = "Базовая цена (" .. UIKit.FormatMoney(t.maxBudget) .. ")",
				Size = UDim2.fromOffset(196, 28),
				Bg = if canSubmit then UIKit.Theme.Accent else UIKit.Theme.Chrome,
				Color = if canSubmit then UIKit.Theme.Text else UIKit.Theme.InkMuted,
				Disabled = not canSubmit,
				TextSize = 11,
				LayoutOrder = 2,
				OnClick = function() h.invoke("SubmitTenderBid", { tenderId = t.id, priceTier = "base" }) end,
				Parent = bRow,
			})
		end

	elseif subTab == "Markets" then
		local activeSub = WorldMarkets.ById[selectedSubId] or WorldMarkets.Subregions[1]
		if activeSub then
			selectedSubId = activeSub.Id
		end
		local rivalEvents = comp.rivalEvents or {}
		local latestRivalEv = rivalEvents[1]

		-- Top bar: Global KPI + View Mode Toggle + News Journal Toggle
		local topStrip = h.makeBox({
			Name = "MarketsTopStrip",
			Size = UDim2.new(1, 0, 0, 28),
			Bg = if comp.taxFrozen then Color3.fromRGB(252, 236, 234) else UIKit.Theme.PaperAlt,
			StrokeCol = if comp.taxFrozen then UIKit.Theme.RedDark else UIKit.Theme.BorderPaper,
			Pad = { 8, 3 },
			Parent = stage,
		})
		local globalKpiTxt = if comp.taxFrozen
			then "НАЛОГОВЫЙ АРЕСТ: выход на новые рынки закрыт, таможня -15% — оплатите долг в Офисе!"
			elseif latestRivalEv and not newsLogExpanded
			then string.format(
				"Рынки: %d/%d · Компаний в мире: %d · Ср. доля: %.1f%% · СВОДКА: %s",
				comp.activeMarketCount or 0,
				#WorldMarkets.Subregions,
				comp.totalGlobalCompanies or 50,
				comp.avgPlayerSharePct or 0,
				latestRivalEv.text or ""
			)
			else string.format(
				"Активных рынков: %d/%d · Компаний на рынках: %d · Средняя доля: %.1f%%",
				comp.activeMarketCount or 0,
				#WorldMarkets.Subregions,
				comp.totalGlobalCompanies or 50,
				comp.avgPlayerSharePct or 0
			)
		h.makeLbl({
			Text = globalKpiTxt,
			Size = UDim2.new(1, -190, 1, 0),
			Font = UIKit.FontBold,
			TextSize = 11,
			Color = if comp.taxFrozen then UIKit.Theme.RedDark elseif latestRivalEv then UIKit.Theme.Primary else UIKit.Theme.Ink,
			Wrap = false,
			Truncate = true,
			Parent = topStrip,
		})
		h.makeBtn({
			Name = "BtnToggleMarketsView",
			Text = if marketsViewMode == "Map" then "Список" else "Карта мира",
			Size = UDim2.fromOffset(82, 20),
			Position = UDim2.new(1, -100, 0.5, 0),
			AnchorPoint = Vector2.new(1, 0.5),
			Bg = UIKit.Theme.Paper,
			Color = UIKit.Theme.Ink,
			StrokeCol = UIKit.Theme.BorderPaper,
			TextSize = 10,
			OnClick = function()
				marketsViewMode = if marketsViewMode == "Map" then "List" else "Map"
				h.requestRender()
			end,
			Parent = topStrip,
		})
		h.makeBtn({
			Name = "BtnToggleRivalLog",
			Text = if newsLogExpanded then "Свернуть" else string.format("Журнал (%d)", #rivalEvents),
			Size = UDim2.fromOffset(94, 20),
			Position = UDim2.new(1, 0, 0.5, 0),
			AnchorPoint = Vector2.new(1, 0.5),
			Bg = if newsLogExpanded then UIKit.Theme.Accent else UIKit.Theme.Paper,
			Color = if newsLogExpanded then UIKit.Theme.Text else UIKit.Theme.Ink,
			StrokeCol = UIKit.Theme.BorderPaper,
			Disabled = #rivalEvents == 0,
			TextSize = 10,
			OnClick = function()
				newsLogExpanded = not newsLogExpanded
				h.requestRender()
			end,
			Parent = topStrip,
		})

		local contentTop = 34
		if newsLogExpanded and #rivalEvents > 0 then
			local showRows = math.min(5, #rivalEvents)
			local newsH = 12 + showRows * 15
			local newsDrawer = h.makeBox({
				Name = "RivalNewsTicker",
				Size = UDim2.new(1, 0, 0, newsH),
				Position = UDim2.fromOffset(0, 32),
				Bg = Color3.fromRGB(248, 240, 232),
				StrokeCol = UIKit.Theme.Primary,
				Pad = { 8, 5 },
				Parent = stage,
			})
			local nowSec = os.time()
			for eIdx = 1, showRows do
				local ev = rivalEvents[eIdx]
				local ageSec = math.max(0, nowSec - (ev.at or nowSec))
				local ageTag = if ageSec < 60 then (tostring(ageSec) .. "с") else (tostring(math.floor(ageSec / 60)) .. "м")
				h.makeLbl({
					Text = string.format("[%s] %s", ageTag, tostring(ev.text or "")),
					Size = UDim2.new(1, 0, 0, 14),
					Position = UDim2.fromOffset(0, (eIdx - 1) * 15),
					Font = UIKit.FontMono,
					TextSize = 10,
					Color = UIKit.Theme.Ink,
					Wrap = false,
					Truncate = true,
					Parent = newsDrawer,
				})
			end
			contentTop = 36 + newsH
		end

		if marketsViewMode == "List" then
			local listScroll = h.makeScrollPane({
				Name = "WorldMarketsListScroll",
				Size = UDim2.new(1, 0, 1, -contentTop),
				Position = UDim2.fromOffset(0, contentTop),
				Bg = UIKit.Theme.Paper,
				Pad = 4,
				ListGap = 6,
				Parent = stage,
			})
			local sortedSubs = {}
			for _, sub in ipairs(WorldMarkets.Subregions) do
				table.insert(sortedSubs, sub)
			end
			table.sort(sortedSubs, function(a, b)
				local da = comp.marketDetails and comp.marketDetails[a.Id]
				local db = comp.marketDetails and comp.marketDetails[b.Id]
				local aa = if da and da.activeEntry then 1 else 0
				local ab = if db and db.activeEntry then 1 else 0
				if aa ~= ab then return aa > ab end
				return a.DemandUnits > b.DemandUnits
			end)
			for idx, sub in ipairs(sortedSubs) do
				local det = (comp.marketDetails and comp.marketDetails[sub.Id]) or {}
				local ent = det.activeEntry
				local row = h.makeBox({
					Size = UDim2.new(1, 0, 0, 42),
					Bg = if sub.Id == selectedSubId then Color3.fromRGB(232, 240, 248) else UIKit.Theme.PaperAlt,
					StrokeCol = if ent and not ent.paused then UIKit.Theme.GreenDark elseif sub.Id == selectedSubId then UIKit.Theme.Accent else UIKit.Theme.BorderPaper,
					Pad = { 10, 4 },
					LayoutOrder = idx,
					Parent = listScroll,
				})
				local stText = if ent and ent.paused
					then ("ПАУЗА (" .. tostring(ent.pauseReason or "") .. ")")
					elseif ent
					then string.format("Активно: доля %.1f%% · склад %d шт. · цикл %s", det.playerSharePct or 0, det.stock or 0, UIKit.FormatMoney(ent.lastProfit or 0))
					else string.format("Свободен · пошлина %d%% · спрос %d шт. · чек x%.2f", sub.TariffPct, sub.DemandUnits, sub.PriceMult)
				h.makeLbl({
					Text = string.format("[%s] %s · %d компаний (лидер: %s G%d %dP)", sub.ShortCode or sub.Id, sub.Name, det.rivalCount or 5, det.topRivalName or "?", det.topRivalGen or 1, det.topRivalPerf or 0),
					Size = UDim2.new(1, -134, 0, 18),
					Font = UIKit.FontBold,
					TextSize = 11,
					Color = UIKit.Theme.Ink,
					Wrap = false,
					Truncate = true,
					Parent = row,
				})
				h.makeLbl({
					Text = stText,
					Size = UDim2.new(1, -134, 0, 15),
					Position = UDim2.fromOffset(0, 18),
					Font = UIKit.FontMono,
					TextSize = 10,
					Color = if ent and ent.paused then UIKit.Theme.RedDark elseif ent then UIKit.Theme.GreenDark else UIKit.Theme.InkMuted,
					Wrap = false,
					Truncate = true,
					Parent = row,
				})
				h.makeBtn({
					Text = "Открыть на карте",
					Size = UDim2.fromOffset(124, 26),
					Position = UDim2.new(1, 0, 0.5, 0),
					AnchorPoint = Vector2.new(1, 0.5),
					Bg = UIKit.Theme.Accent,
					Color = UIKit.Theme.Text,
					TextSize = 10,
					OnClick = function()
						selectedSubId = sub.Id
						regionFilter = sub.RegionId
						marketsViewMode = "Map"
						h.requestRender()
					end,
					Parent = row,
				})
			end
		else
			-- Split Interactive World Map (Left 56%) + Region Inspector (Right 44%)
			local splitArea = h.makeBox({
				Name = "MarketsMapSplit",
				Size = UDim2.new(1, 0, 1, -contentTop),
				Position = UDim2.fromOffset(0, contentTop),
				Trans = 1,
				Parent = stage,
			})

			local leftPane = h.makeBox({
				Name = "WorldMapPane",
				Size = UDim2.new(0.56, -4, 1, 0),
				Trans = 1,
				Parent = splitArea,
			})
			local mapHdr = h.makeBox({
				Size = UDim2.new(1, 0, 0, 20),
				Trans = 1,
				Parent = leftPane,
			})
			h.makeLbl({
				Text = "КАРТА МИРА · Нажмите на регион",
				Size = UDim2.new(0.46, 0, 1, 0),
				Font = UIKit.FontBold,
				TextSize = 11,
				Color = UIKit.Theme.Accent,
				Parent = mapHdr,
			})
			local macroChip = comp.macroEventSummary or ""
			h.makeLbl({
				Text = if macroChip ~= "" then ("Макро: " .. macroChip) else "Макро: стабильный спрос",
				Size = UDim2.new(0.54, 0, 1, 0),
				Position = UDim2.fromScale(1, 0),
				AnchorPoint = Vector2.new(1, 0),
				AlignX = Enum.TextXAlignment.Right,
				Font = UIKit.FontMono,
				TextSize = 10,
				Color = UIKit.Theme.InkMuted,
				Wrap = false,
				Truncate = true,
				Parent = mapHdr,
			})

			local mapViewport = h.makeBox({
				Name = "WorldMapViewport",
				Size = UDim2.new(1, 0, 1, -50),
				Position = UDim2.fromOffset(0, 22),
				Bg = Color3.fromRGB(189, 204, 217),
				StrokeCol = UIKit.Theme.BorderPaper,
				Clips = true,
				Parent = leftPane,
			})
			local mapCanvas = h.makeBox({
				Name = "WorldMapCanvas",
				Size = UDim2.fromScale(1, 1),
				Position = UDim2.fromScale(0.5, 0.5),
				AnchorPoint = Vector2.new(0.5, 0.5),
				Trans = 1,
				Parent = mapViewport,
			})
			local aspect = Instance.new("UIAspectRatioConstraint")
			aspect.AspectRatio = WorldMarkets.WorldMapAspect or (16 / 9)
			aspect.AspectType = Enum.AspectType.FitWithinMaxSize
			aspect.DominantAxis = Enum.DominantAxis.Width
			aspect.Parent = mapCanvas

			local mapImg = Instance.new("ImageLabel")
			mapImg.Name = "WorldMapImage"
			mapImg.Size = UDim2.fromScale(1, 1)
			mapImg.BackgroundTransparency = 1
			mapImg.BorderSizePixel = 0
			mapImg.Image = WorldMarkets.WorldMapAssetId or ""
			mapImg.ScaleType = Enum.ScaleType.Stretch
			mapImg.ZIndex = 1
			mapImg.Parent = mapCanvas

			for _, sub in ipairs(WorldMarkets.Subregions) do
				local det = (comp.marketDetails and comp.marketDetails[sub.Id]) or {}
				local ent = det.activeEntry
				local isSelected = (sub.Id == selectedSubId)
				local pinBg = UIKit.Theme.Paper
				local pinTxtCol = UIKit.Theme.Ink
				local pinStroke = UIKit.Theme.BorderPaper
				if ent then
					if ent.paused or det.priceWarActive then
						pinBg = UIKit.Theme.RedDark
						pinTxtCol = UIKit.Theme.Text
						pinStroke = UIKit.Theme.Ink
					elseif (det.stock or 0) <= 0 then
						pinBg = UIKit.Theme.Amber or UIKit.Theme.Primary
						pinTxtCol = UIKit.Theme.Text
						pinStroke = UIKit.Theme.Ink
					else
						pinBg = UIKit.Theme.GreenDark
						pinTxtCol = UIKit.Theme.Text
						pinStroke = UIKit.Theme.Ink
					end
				elseif det.certified or det.hasHub then
					pinBg = UIKit.Theme.Accent
					pinTxtCol = UIKit.Theme.Text
					pinStroke = UIKit.Theme.Ink
				end
				if isSelected then
					pinStroke = UIKit.Theme.Primary
				end
				local pinLabel = if ent
					then string.format("%s %.0f%%", sub.ShortCode or sub.Id, det.playerSharePct or 0)
					else (sub.ShortCode or sub.Id)
				local pinBtn = h.makeBtn({
					Name = "MapPin_" .. sub.Id,
					Text = pinLabel,
					Size = UDim2.fromOffset(0, 18),
					Position = UDim2.fromScale(sub.MapX or 0.5, sub.MapY or 0.5),
					AnchorPoint = Vector2.new(0.5, 0.5),
					AutomaticSize = Enum.AutomaticSize.X,
					PadX = 4,
					Font = UIKit.FontMono,
					TextSize = 9,
					Bg = pinBg,
					Color = pinTxtCol,
					StrokeCol = pinStroke,
					Corner = 0,
					ZIndex = if isSelected then 8 elseif ent then 5 else 3,
					OnClick = function()
						selectedSubId = sub.Id
						regionFilter = sub.RegionId
						h.requestRender()
					end,
					Parent = mapCanvas,
				})
				if isSelected then
					local stObj = pinBtn:FindFirstChildOfClass("UIStroke")
					if stObj then stObj.Thickness = 2 end
				end
			end

			local mapFoot = h.makeBox({
				Name = "MapFooterBar",
				Size = UDim2.new(1, 0, 0, 24),
				Position = UDim2.new(0, 0, 1, -24),
				Trans = 1,
				Parent = leftPane,
			})
			local quickJumps = h.makeRow(mapFoot, 1, 4)
			quickJumps.Size = UDim2.new(0.62, 0, 1, 0)
			for rIdx, reg in ipairs(WorldMarkets.Regions) do
				local activeContinent = (activeSub and activeSub.RegionId == reg.Id)
				local shortReg = if reg.Id == "NorthAmerica" then "С.Ам"
					elseif reg.Id == "SouthAmerica" then "Ю.Ам"
					elseif reg.Id == "Europe" then "Евр."
					elseif reg.Id == "Africa" then "Афр."
					else reg.Name
				h.makeBtn({
					Text = shortReg,
					Size = UDim2.fromOffset(0, 22),
					AutomaticSize = Enum.AutomaticSize.X,
					PadX = 6,
					Bg = if activeContinent then UIKit.Theme.Primary else UIKit.Theme.PaperAlt,
					Color = if activeContinent then UIKit.Theme.Text else UIKit.Theme.Ink,
					StrokeCol = UIKit.Theme.BorderPaper,
					TextSize = 10,
					LayoutOrder = rIdx,
					OnClick = function()
						for _, s in ipairs(WorldMarkets.Subregions) do
							if s.RegionId == reg.Id then
								selectedSubId = s.Id
								regionFilter = reg.Id
								break
							end
						end
						h.requestRender()
					end,
					Parent = quickJumps,
				})
			end
			h.makeLbl({
				Text = "Зелён: норм · Красн: война/пауза · Син: серт.",
				Size = UDim2.new(0.38, 0, 1, 0),
				Position = UDim2.fromScale(1, 0),
				AnchorPoint = Vector2.new(1, 0),
				AlignX = Enum.TextXAlignment.Right,
				Font = UIKit.FontMono,
				TextSize = 9,
				Color = UIKit.Theme.InkMuted,
				Wrap = false,
				Truncate = true,
				Parent = mapFoot,
			})

			-- Right Pane: Region Inspector
			local inspector = h.makeScrollPane({
				Name = "RegionInspectorScroll",
				Size = UDim2.new(0.44, -4, 1, 0),
				Position = UDim2.new(1, 0, 0, 0),
				Bg = UIKit.Theme.PaperAlt,
				Pad = 8,
				ListGap = 8,
				Parent = splitArea,
			})
			inspector.AnchorPoint = Vector2.new(1, 0)

			local sub = activeSub
			local det = (comp.marketDetails and comp.marketDetails[sub.Id]) or {}
			local activeEntry = det.activeEntry
			local chosenBoardId = marketBoardPick[sub.Id] or (activeEntry and activeEntry.boardId) or sub.HotBoards[1] or "Powerbank20k"
			local chosenCfg = Boards.List[chosenBoardId]
			local bp = comp.blueprints and comp.blueprints[chosenBoardId]

			-- Inspector Card 1: Region Overview & Spec Requirements
			local infoCard = h.makeBox({
				Name = "RegionOverviewCard",
				Size = UDim2.new(1, 0, 0, 108),
				Bg = UIKit.Theme.Paper,
				StrokeCol = if activeEntry and not activeEntry.paused then UIKit.Theme.GreenDark elseif activeEntry and activeEntry.paused then UIKit.Theme.RedDark else UIKit.Theme.BorderPaper,
				Pad = 8,
				LayoutOrder = 1,
				Parent = inspector,
			})
			local effTariff = if det.hasHub then math.round(sub.TariffPct * 0.3) else sub.TariffPct
			h.makeLbl({
				Text = string.format("[%s] %s", sub.ShortCode or sub.Id, sub.Name),
				Size = UDim2.new(0.60, 0, 0, 18),
				Font = UIKit.FontBold,
				TextSize = 13,
				Color = UIKit.Theme.Ink,
				Wrap = false,
				Truncate = true,
				Parent = infoCard,
			})
			h.makeLbl({
				Text = string.format("Пошлина %d%% · x%.2f", effTariff, sub.PriceMult),
				Size = UDim2.new(0.40, 0, 0, 18),
				Position = UDim2.fromScale(1, 0),
				AnchorPoint = Vector2.new(1, 0),
				AlignX = Enum.TextXAlignment.Right,
				Font = UIKit.FontMono,
				TextSize = 10,
				Color = UIKit.Theme.Accent,
				Parent = infoCard,
			})
			h.makeLbl({
				Text = sub.Summary,
				Size = UDim2.new(1, 0, 0, 26),
				Position = UDim2.fromOffset(0, 20),
				TextSize = 10,
				Color = UIKit.Theme.InkMuted,
				Parent = infoCard,
			})
			local evDemMult = det.evDemandMult or 1.0
			local evPriceMult = det.evPriceMult or 1.0
			local macroTag = if math.abs(evDemMult - 1.0) > 0.01 or math.abs(evPriceMult - 1.0) > 0.01
				then string.format(" · Макро: спрос %+d%%, цена %+d%%", math.round((evDemMult - 1) * 100), math.round((evPriceMult - 1) * 100))
				else ""
			h.makeLbl({
				Text = string.format("Спрос: %d шт. · Листинг: -%s/ц.%s", sub.DemandUnits, UIKit.FormatMoney(det.listingFee or sub.ListingFee or 6), macroTag),
				Size = UDim2.new(1, 0, 0, 15),
				Position = UDim2.fromOffset(0, 48),
				Font = UIKit.FontMono,
				TextSize = 10,
				Color = UIKit.Theme.Ink,
				Wrap = false,
				Truncate = true,
				Parent = infoCard,
			})
			local req = sub.Requirements
			local reqRow = h.makeRow(infoCard, 1, 5)
			reqRow.Position = UDim2.fromOffset(0, 67)
			reqRow.Size = UDim2.new(1, 0, 0, 22)
			local reqChips = {
				{ lbl = string.format("≤%d°C", req.maxTempC), ok = bp and bp.tempC <= req.maxTempC },
				{ lbl = string.format("≤%d дБ", req.maxNoiseDb), ok = bp and bp.noiseDb <= req.maxNoiseDb },
				{ lbl = string.format("Балл ≥%d", req.minScore), ok = bp and bp.score >= req.minScore },
				{ lbl = string.format("КПД ≥%d%%", req.minEfficiency or 80), ok = bp and bp.efficiencyPct >= (req.minEfficiency or 80) },
			}
			for rcIdx, rc in ipairs(reqChips) do
				h.makeLbl({
					Text = rc.lbl,
					Size = UDim2.fromOffset(0, 20),
					AutomaticSize = Enum.AutomaticSize.X,
					PadX = 6,
					Bg = if not bp then UIKit.Theme.PaperAlt elseif rc.ok then Color3.fromRGB(224, 240, 228) else Color3.fromRGB(248, 226, 224),
					Color = if not bp then UIKit.Theme.InkMuted elseif rc.ok then UIKit.Theme.GreenDark else UIKit.Theme.RedDark,
					Font = UIKit.FontMono,
					TextSize = 10,
					LayoutOrder = rcIdx,
					Parent = reqRow,
				})
			end

			-- Inspector Card 2: Model Controls, Revision, Pricing & Logistics
			local ctrlCardH = if activeEntry then 176 else 102
			local ctrlCard = h.makeBox({
				Name = "RegionControlCard",
				Size = UDim2.new(1, 0, 0, ctrlCardH),
				Bg = UIKit.Theme.Paper,
				StrokeCol = UIKit.Theme.BorderPaper,
				Pad = 8,
				LayoutOrder = 2,
				Parent = inspector,
			})
			local bRow1 = h.makeRow(ctrlCard, 1, 4)
			bRow1.Size = UDim2.new(1, 0, 0, 26)
			local rawModelTitle = (chosenCfg and chosenCfg.Name:match("^[^%(]+") or chosenBoardId):match("^%s*(.-)%s*$")
			local shortModel = if utf8.len(rawModelTitle) and utf8.len(rawModelTitle) > 13 then (string.sub(rawModelTitle, 1, utf8.offset(rawModelTitle, 13) - 1) .. "…") else rawModelTitle
			h.makeBtn({
				Text = shortModel,
				Size = UDim2.fromOffset(132, 26),
				Bg = UIKit.Theme.PaperAlt,
				Color = UIKit.Theme.Ink,
				StrokeCol = UIKit.Theme.BorderPaper,
				TextSize = 10,
				LayoutOrder = 1,
				OnClick = function()
					local list = sub.HotBoards
					local curI = table.find(list, chosenBoardId) or 0
					marketBoardPick[sub.Id] = list[(curI % #list) + 1]
					h.requestRender()
				end,
				Parent = bRow1,
			})
			h.makeBtn({
				Text = if det.certified then "Серт. ✓" else "Сертиф.",
				Size = UDim2.fromOffset(68, 26),
				Bg = if det.certified then UIKit.Theme.GreenDark else UIKit.Theme.Accent,
				Color = UIKit.Theme.Text,
				TextSize = 10,
				LayoutOrder = 2,
				OnClick = function()
					h.invoke("CertifyMarket", { subregionId = sub.Id, boardId = chosenBoardId })
				end,
				Parent = bRow1,
			})
			if not activeEntry then
				local taxBlocked = comp.taxFrozen == true
				h.makeBtn({
					Text = if taxBlocked then "Арест" else "Выйти на рынок",
					Size = UDim2.fromOffset(118, 26),
					Bg = if taxBlocked then UIKit.Theme.Chrome else UIKit.Theme.GreenDark,
					Color = if taxBlocked then UIKit.Theme.RedDark else UIKit.Theme.Text,
					Disabled = taxBlocked,
					TextSize = 10,
					LayoutOrder = 3,
					OnClick = function()
						h.invoke("EnterMarket", { subregionId = sub.Id, boardId = chosenBoardId })
					end,
					Parent = bRow1,
				})
			else
				h.makeBtn({
					Text = "Стоп экспорт",
					Size = UDim2.fromOffset(96, 26),
					Bg = UIKit.Theme.RedDark,
					Color = UIKit.Theme.Text,
					TextSize = 10,
					LayoutOrder = 3,
					OnClick = function()
						h.invoke("LeaveMarket", { subregionId = sub.Id })
					end,
					Parent = bRow1,
				})
			end
			if (sub.HubCost or 0) > 0 and not det.hasHub then
				h.makeBtn({
					Text = "Цех " .. UIKit.FormatMoney(sub.HubCost),
					Size = UDim2.fromOffset(92, 26),
					Bg = UIKit.Theme.Primary,
					Color = UIKit.Theme.Text,
					TextSize = 10,
					LayoutOrder = 4,
					OnClick = function()
						h.invoke("BuildLocalHub", { subregionId = sub.Id })
					end,
					Parent = bRow1,
				})
			elseif det.hasHub then
				h.makeLbl({
					Text = "Цех ✓",
					Size = UDim2.fromOffset(52, 26),
					AlignX = Enum.TextXAlignment.Center,
					Color = UIKit.Theme.GreenDark,
					Font = UIKit.FontBold,
					TextSize = 10,
					LayoutOrder = 4,
					Parent = bRow1,
				})
			end

			local factoryRateTxt = if det.batchUnitCost and det.batchUnitCost > 0
				then string.format("Фабрика: $%d/шт. (+%d%%)", det.batchUnitCost, det.factoryMarkupPct or 24)
				else "Фабрика: нужен чертёж"

			if activeEntry then
				local stockCount = det.stock or activeEntry.stock or 0
				local posLabel = if det.positionStatus == "leader" then "Лидер" elseif det.positionStatus == "behind" then "Отстаёт" else "Наравне"
				local outNote = if det.outdatedModel and bp then string.format(" -> нов. G%d", bp.gen or 1) else ""
				local statusTxt = if activeEntry.paused and activeEntry.pauseReason == "empty"
					then "ПАУЗА: склад пуст 2 цикла — отгрузите устройства или закажите на фабрике!"
					elseif activeEntry.paused
					then "ПАУЗА (Recall): улучшите чертёж и нажмите «Перезапуск»"
					else string.format("В продаже: %s (Gen %d · %dP · %s%s)\nСклад: %d шт. · Цикл: %d шт. (%s)", activeEntry.boardName, det.deployedGen or 1, det.deployedPerf or 0, posLabel, outNote, stockCount, activeEntry.lastUnits or 0, UIKit.FormatMoney(activeEntry.lastProfit or 0))
				h.makeLbl({
					Text = statusTxt,
					Size = UDim2.new(1, 0, 0, 32),
					Position = UDim2.fromOffset(0, 31),
					Font = UIKit.FontBold,
					TextSize = 10,
					Color = if activeEntry.paused then UIKit.Theme.RedDark elseif stockCount <= 0 then UIKit.Theme.Primary else UIKit.Theme.GreenDark,
					Parent = ctrlCard,
				})

				local bRow2 = h.makeRow(ctrlCard, 2, 4)
				bRow2.Position = UDim2.fromOffset(0, 67)
				bRow2.Size = UDim2.new(1, 0, 0, 26)
				local readyCnt = det.matchingFinishedCount or 0
				local canShip = readyCnt > 0 and (activeEntry.pauseReason ~= "recall")
				h.makeBtn({
					Text = string.format("Со склада (%d)", readyCnt),
					Size = UDim2.fromOffset(118, 26),
					Bg = if canShip then UIKit.Theme.GreenDark else UIKit.Theme.Chrome,
					Color = if canShip then UIKit.Theme.Text else UIKit.Theme.InkMuted,
					Disabled = not canShip,
					TextSize = 10,
					LayoutOrder = 1,
					OnClick = function()
						h.invoke("ShipMarketStock", { subregionId = sub.Id, amount = readyCnt })
					end,
					Parent = bRow2,
				})
				local maxBatchCap = math.max(comp.batchCap or 0, if det.hasHub then 8 else 0)
				local batchQty = if maxBatchCap > 0 then math.min(maxBatchCap, 6) else 0
				local batchCost = (det.batchUnitCost or 28) * batchQty
				local canBatch = (maxBatchCap > 0) and (activeEntry.pauseReason ~= "recall") and ((st.cash or 0) >= batchCost)
				h.makeBtn({
					Text = if maxBatchCap > 0 then string.format("Фабрика +%d (%s)", batchQty, UIKit.FormatMoney(batchCost)) else "Нужен R&D SMD",
					Size = UDim2.fromOffset(142, 26),
					Bg = if canBatch then UIKit.Theme.Accent else UIKit.Theme.Chrome,
					Color = if canBatch then UIKit.Theme.Text else UIKit.Theme.InkMuted,
					Disabled = not canBatch,
					TextSize = 10,
					LayoutOrder = 2,
					OnClick = function()
						h.invoke("OrderContractBatch", { subregionId = sub.Id, qty = batchQty })
					end,
					Parent = bRow2,
				})
				local canRefresh = det.canRefreshModel == true
				local refreshBtnTxt = if activeEntry.pauseReason == "recall"
					then "Перезапуск (Recall)"
					elseif canRefresh
					then "Обновить ревизию"
					else "Ревизия актуальна ✓"
				h.makeBtn({
					Text = refreshBtnTxt,
					Size = UDim2.fromOffset(140, 26),
					Bg = if canRefresh then UIKit.Theme.Primary else UIKit.Theme.Chrome,
					Color = if canRefresh then UIKit.Theme.Text else UIKit.Theme.InkMuted,
					StrokeCol = UIKit.Theme.BorderPaper,
					Disabled = not canRefresh,
					TextSize = 10,
					LayoutOrder = 3,
					OnClick = function()
						h.invoke("RefreshMarketBlueprint", { subregionId = sub.Id })
					end,
					Parent = bRow2,
				})

				local bRow3 = h.makeRow(ctrlCard, 3, 4)
				bRow3.Position = UDim2.fromOffset(0, 100)
				bRow3.Size = UDim2.new(1, 0, 0, 26)
				h.makeLbl({
					Text = "Цена:",
					Size = UDim2.fromOffset(34, 24),
					Font = UIKit.FontBold,
					TextSize = 10,
					Color = UIKit.Theme.InkMuted,
					LayoutOrder = 1,
					Parent = bRow3,
				})
				local curOffset = det.priceOffset or (activeEntry.priceOffset or 0)
				local tiers = {
					{ val = -0.15, lbl = "-15%" },
					{ val = -0.05, lbl = "-5%" },
					{ val = 0, lbl = "0%" },
					{ val = 0.10, lbl = "+10%" },
					{ val = 0.20, lbl = "+20%" },
				}
				for pIdx, pTier in ipairs(tiers) do
					local isSelected = math.abs(curOffset - pTier.val) < 0.005
					local activeBg = if pTier.val < 0 and det.priceWarActive then UIKit.Theme.GreenDark else UIKit.Theme.Accent
					h.makeBtn({
						Name = string.format("PriceBtn_%s_%d", sub.Id, pIdx),
						Text = pTier.lbl,
						Size = UDim2.fromOffset(44, 24),
						Bg = if isSelected then activeBg else UIKit.Theme.PaperAlt,
						Color = if isSelected then UIKit.Theme.Text else UIKit.Theme.Ink,
						StrokeCol = UIKit.Theme.BorderPaper,
						TextSize = 10,
						LayoutOrder = pIdx + 1,
						OnClick = function()
							h.invoke("SetMarketPrice", { subregionId = sub.Id, offset = pTier.val })
						end,
						Parent = bRow3,
					})
				end
				h.makeLbl({
					Text = string.format("≈$%d/шт.", det.estUnitSell or 0),
					Size = UDim2.fromOffset(82, 24),
					AlignX = Enum.TextXAlignment.Right,
					Font = UIKit.FontMono,
					TextSize = 10,
					Color = UIKit.Theme.GreenDark,
					LayoutOrder = 8,
					Parent = bRow3,
				})

				h.makeLbl({
					Text = factoryRateTxt,
					Size = UDim2.new(1, 0, 0, 16),
					Position = UDim2.fromOffset(0, 134),
					Font = UIKit.FontMono,
					TextSize = 10,
					Color = UIKit.Theme.InkMuted,
					Parent = ctrlCard,
				})
			else
				local preTxt = if bp
					then string.format("Чертёж готов: %s (Gen %d · %d Perf · прогноз доли %.1f%%)\nНа складе цеха: %d шт. · %s · Выручка ≈$%d/шт.", bp.boardName, bp.gen or 1, bp.perfIndex or 0, det.playerSharePct or 0, det.matchingFinishedCount or 0, factoryRateTxt, det.estUnitSell or 0)
					else string.format("Нет чертежа «%s» — соберите и протестируйте прототип на верстаке!", chosenCfg and chosenCfg.Name or chosenBoardId)
				h.makeLbl({
					Text = preTxt,
					Size = UDim2.new(1, 0, 0, 42),
					Position = UDim2.fromOffset(0, 34),
					TextSize = 10,
					Color = if bp then UIKit.Theme.Ink else UIKit.Theme.Primary,
					Parent = ctrlCard,
				})
			end

			-- Inspector Card 3: Ranked Market Share & Full Competitor Roster
			local compList = det.competitors or det.shares or {}
			local rivalsCardH = 56 + #compList * 40
			local rivalsCard = h.makeBox({
				Name = "RegionRivalsCard",
				Size = UDim2.new(1, 0, 0, rivalsCardH),
				Bg = UIKit.Theme.Paper,
				StrokeCol = UIKit.Theme.BorderPaper,
				Pad = 8,
				LayoutOrder = 3,
				Parent = inspector,
			})
			h.makeLbl({
				Text = string.format("КОНКУРЕНТЫ (%d комп.)", #compList),
				Size = UDim2.new(0.54, 0, 0, 16),
				Font = UIKit.FontBold,
				TextSize = 11,
				Color = UIKit.Theme.Accent,
				Parent = rivalsCard,
			})
			if det.priceWarActive then
				h.makeLbl({
					Text = string.format("ДЕМПИНГ %s -%d%% (%dц)", det.priceWarBrand or "Rival", det.priceWarDiscPct or 15, det.priceWarCycles or 1),
					Size = UDim2.new(0.46, 0, 0, 16),
					Position = UDim2.fromScale(1, 0),
					AnchorPoint = Vector2.new(1, 0),
					AlignX = Enum.TextXAlignment.Right,
					Font = UIKit.FontMono,
					TextSize = 9,
					Color = UIKit.Theme.RedDark,
					Wrap = false,
					Truncate = true,
					Parent = rivalsCard,
				})
			end

			local shareRow = h.makeBox({
				Size = UDim2.new(1, 0, 0, 18),
				Position = UDim2.fromOffset(0, 20),
				Bg = UIKit.Theme.Chrome,
				StrokeCol = UIKit.Theme.BorderPaper,
				Clips = true,
				Parent = rivalsCard,
			})
			local sl = UIKit.MakeList(shareRow, 0, Enum.FillDirection.Horizontal)
			local palette = {
				Color3.fromRGB(92, 108, 126),
				Color3.fromRGB(136, 126, 112),
				Color3.fromRGB(118, 96, 112),
				Color3.fromRGB(102, 124, 118),
				Color3.fromRGB(142, 112, 92),
				Color3.fromRGB(110, 118, 128),
			}
			for sIdx, sh in ipairs(compList) do
				local wFrac = math.max(0.01, (sh.sharePct or 0) / 100)
				h.makeLbl({
					Text = if (sh.sharePct or 0) >= 10 then string.format("%.0f%%", sh.sharePct or 0) else "",
					Size = UDim2.fromScale(wFrac, 1),
					Bg = if sh.isPlayer then UIKit.Theme.GreenDark else palette[((sIdx - 1) % #palette) + 1],
					Color = UIKit.Theme.Text,
					Font = UIKit.FontMono,
					TextSize = 9,
					AlignX = Enum.TextXAlignment.Center,
					Wrap = false,
					LayoutOrder = sIdx,
					Parent = shareRow,
				})
			end
			local _ = sl

			for cIdx, sh in ipairs(compList) do
				local rowY = 44 + (cIdx - 1) * 40
				local cRow = h.makeBox({
					Size = UDim2.new(1, 0, 0, 37),
					Position = UDim2.fromOffset(0, rowY),
					Bg = if sh.isPlayer then Color3.fromRGB(224, 240, 228) elseif sh.priceWarActive then Color3.fromRGB(252, 238, 236) else UIKit.Theme.PaperAlt,
					StrokeCol = if sh.isPlayer then UIKit.Theme.GreenDark elseif sh.priceWarActive then UIKit.Theme.RedDark else UIKit.Theme.BorderPaper,
					Pad = { 6, 3 },
					Parent = rivalsCard,
				})
				local tag = if sh.isPlayer
					then "[ВЫ]"
					elseif sh.priceWarActive
					then string.format("[-%d%%]", sh.priceWarDiscPct or 15)
					elseif sh.isNewEntrant
					then "[НОВЫЙ]"
					elseif sh.promoActive
					then "[ПРОМО]"
					else string.format("[%s]", sh.archetypeLbl or "Локал.")
				h.makeLbl({
					Text = string.format("#%d %s %s", cIdx, sh.name or "?", tag),
					Size = UDim2.new(0.55, 0, 0, 16),
					Font = if sh.isPlayer then UIKit.FontBold else UIKit.FontSans,
					TextSize = 10,
					Color = if sh.isPlayer then UIKit.Theme.GreenDark elseif sh.priceWarActive then UIKit.Theme.RedDark else UIKit.Theme.Ink,
					Wrap = false,
					Truncate = true,
					Parent = cRow,
				})
				h.makeLbl({
					Text = string.format("G%d·%dP·%d°C  %.1f%%", sh.gen or 1, sh.perf or 0, sh.tempC or 42, sh.sharePct or 0),
					Size = UDim2.new(0.45, 0, 0, 16),
					Position = UDim2.fromScale(1, 0),
					AnchorPoint = Vector2.new(1, 0),
					AlignX = Enum.TextXAlignment.Right,
					Font = UIKit.FontMono,
					TextSize = 10,
					Color = if sh.isPlayer then UIKit.Theme.GreenDark else UIKit.Theme.Ink,
					Wrap = false,
					Parent = cRow,
				})

				local rdText = ""
				local rdPct = 0
				local barColor = UIKit.Theme.Accent
				if sh.isPlayer then
					local act = comp.activeResearch
					local rSpd = (comp.researchSpeed and comp.researchSpeed.rpPerSec) or 0
					if act then
						rdPct = math.clamp(math.floor(((act.progressRP or 0) / math.max(1, act.totalRP or act.targetRP or 1)) * 100), 0, 100)
						rdText = string.format("НИОКР: %s · %d%% (%.1f RP/с)", act.name or "Проект", rdPct, rSpd)
					else
						rdText = "НИОКР: проект не запущен"
					end
					barColor = UIKit.Theme.GreenDark
				elseif sh.rdAtCap then
					rdPct = 100
					rdText = if (sh.rdTier or 3) == 3
						then "Предел мастерской (нет комплексов НИОКР)"
						else "Предел региональной лаборатории (макс. Gen 6)"
					barColor = UIKit.Theme.BorderPaper
				else
					rdPct = sh.rdPct or 0
					local boostSuffix = if sh.rdBoosted then " [ФОРСАЖ]" else ""
					rdText = string.format("НИОКР: %s · %d%% (%.1f RP/с)%s", sh.rdProject or "...", rdPct, sh.rdRpSec or 0, boostSuffix)
					barColor = if sh.rdBoosted then Color3.fromRGB(186, 118, 24) else UIKit.Theme.Accent
				end

				h.makeLbl({
					Text = rdText,
					Size = UDim2.new(1, 0, 0, 11),
					Position = UDim2.fromOffset(0, 16),
					Font = UIKit.FontMono,
					TextSize = 9,
					Color = if sh.rdBoosted then Color3.fromRGB(168, 96, 16) elseif sh.isPlayer then UIKit.Theme.GreenDark else UIKit.Theme.InkMuted,
					Wrap = false,
					Truncate = true,
					Parent = cRow,
				})

				local rdTrack = h.makeBox({
					Size = UDim2.new(1, 0, 0, 2),
					Position = UDim2.fromOffset(0, 28),
					Bg = UIKit.Theme.Chrome,
					StrokeCol = false,
					Clips = true,
					Parent = cRow,
				})
				h.makeBox({
					Size = UDim2.fromScale(math.clamp(rdPct / 100, 0, 1), 1),
					Bg = barColor,
					StrokeCol = false,
					Parent = rdTrack,
				})
			end
		end

	elseif subTab == "RD" then
		local unlocked = comp.techUnlocked or {}
		local complexes = comp.complexes or {}
		local endlessLevels = comp.endlessLevels or {}
		local act = comp.activeResearch
		local rSpeed = comp.researchSpeed or {}
		local rpSec = rSpeed.rpPerSec or 0
		local sciCnt = rSpeed.scientistCount or 0
		local cMult = rSpeed.complexMult or 1.0
		local labSeats = rSpeed.labSeats or 2
		local overcrowded = rSpeed.overcrowded == true
		local unlockedCount = comp.unlockedCount or 0
		local totalNodes = #(WorldMarkets.TechTree or {})

		local builtComplexCount = 0
		for _, cx in ipairs(WorldMarkets.ResearchComplexes or {}) do
			if complexes[cx.Id] then builtComplexCount += 1 end
		end
		local totalComplexes = #(WorldMarkets.ResearchComplexes or {})

		local bpCount = comp.blueprintCount or 0
		if bpCount == 0 then
			for _ in pairs(comp.blueprints or {}) do bpCount += 1 end
		end
		local maxBpGen = comp.maxBlueprintGen or 0
		if maxBpGen == 0 then
			for _, bp in pairs(comp.blueprints or {}) do
				if (bp.gen or 1) > maxBpGen then maxBpGen = bp.gen or 1 end
			end
		end

		-- Top Toolbar
		local rdBar = h.makeBox({
			Size = UDim2.new(1, 0, 0, 34),
			Bg = UIKit.Theme.PaperAlt,
			StrokeCol = UIKit.Theme.BorderPaper,
			Pad = { 8, 4 },
			Parent = stage,
		})
		h.makeLbl({
			Text = string.format("НИОКР · %d/%d · Мест %d/%d (%d RP/с, x%.2f) · Gen %d", unlockedCount, totalNodes, sciCnt, labSeats, rpSec, cMult, genLv),
			Size = UDim2.new(0.45, 0, 1, 0),
			Color = if overcrowded then UIKit.Theme.RedDark else UIKit.Theme.Ink,
			Font = UIKit.FontBold,
			TextSize = 11,
			Parent = rdBar,
		})

		local modeBtns = h.makeRow(rdBar, 1, 5)
		modeBtns.Size = UDim2.new(0.55, 0, 1, 0)
		modeBtns.Position = UDim2.fromScale(1, 0.5)
		modeBtns.AnchorPoint = Vector2.new(1, 0.5)
		UIKit.MakeList(modeBtns, 5, Enum.FillDirection.Horizontal).HorizontalAlignment = Enum.HorizontalAlignment.Right

		local rdModes = {
			{ id = "Tree", label = string.format("Древо (%d/%d)", unlockedCount, totalNodes), w = 104 },
			{ id = "Complexes", label = string.format("Комплексы (%d/%d)", builtComplexCount, totalComplexes), w = 120 },
			{ id = "Endless", label = "Прорывы ∞", w = 96 },
			{ id = "Blueprints", label = string.format("Чертежи (%d)", bpCount), w = 102 },
		}
		for mIdx, m in ipairs(rdModes) do
			local isAct = (rdSubMode == m.id)
			h.makeBtn({
				Name = "RDMode_" .. m.id,
				Text = m.label,
				Size = UDim2.fromOffset(m.w, 24),
				Bg = if isAct then UIKit.Theme.Primary else UIKit.Theme.Paper,
				Color = if isAct then UIKit.Theme.Text else UIKit.Theme.Ink,
				StrokeCol = UIKit.Theme.BorderPaper,
				TextSize = 11,
				LayoutOrder = mIdx,
				OnClick = function()
					rdSubMode = m.id
					h.requestRender()
				end,
				Parent = modeBtns,
			})
		end

		local topOffset = 40
		if act then
			topOffset = 84
			local prog = math.clamp((act.progressRP or 0) / math.max(1, act.totalRP or 1), 0, 1)
			local etaTxt = if rpSec > 0
				then string.format("~%d сек.", math.max(1, math.ceil(math.max(0, (act.totalRP or 0) - (act.progressRP or 0)) / rpSec)))
				else "ПАУЗА (нет RP/с)"
			local actBox = h.makeBox({
				Name = "ActiveResearchBanner",
				Size = UDim2.new(1, 0, 0, 38),
				Position = UDim2.fromOffset(0, 40),
				Bg = Color3.fromRGB(235, 243, 250),
				StrokeCol = UIKit.Theme.Accent,
				Pad = { 10, 4 },
				Parent = stage,
			})
			h.makeLbl({
				Text = string.format("В РАБОТЕ: %s · %d / %d RP (%d%%) · %s", act.name or "НИОКР", math.floor(act.progressRP or 0), act.totalRP or 0, math.round(prog * 100), etaTxt),
				Size = UDim2.new(1, -130, 0, 18),
				Font = UIKit.FontBold,
				TextSize = 11,
				Color = if rpSec > 0 then UIKit.Theme.Accent else UIKit.Theme.RedDark,
				Parent = actBox,
			})
			local barBg = Instance.new("Frame")
			barBg.BorderSizePixel = 0
			barBg.BackgroundColor3 = UIKit.Theme.Chrome
			barBg.Size = UDim2.new(1, -130, 0, 6)
			barBg.Position = UDim2.fromOffset(0, 22)
			barBg.Parent = actBox
			local barFill = Instance.new("Frame")
			barFill.BorderSizePixel = 0
			barFill.BackgroundColor3 = if rpSec > 0 then UIKit.Theme.GreenDark else UIKit.Theme.RedDark
			barFill.Size = UDim2.fromScale(prog, 1)
			barFill.Parent = barBg

			h.makeBtn({
				Name = "CancelResearchBtn",
				Text = "Отмена (50%)",
				Size = UDim2.fromOffset(116, 26),
				Position = UDim2.new(1, 0, 0.5, 0),
				AnchorPoint = Vector2.new(1, 0.5),
				Bg = UIKit.Theme.RedDark,
				Color = UIKit.Theme.Text,
				TextSize = 11,
				OnClick = function()
					h.invoke("CancelResearch")
				end,
				Parent = actBox,
			})
		end

		if rdSubMode == "Blueprints" then
			local bpScroll = h.makeScrollPane({
				Name = "BlueprintsScroll",
				Size = UDim2.new(1, 0, 1, -topOffset),
				Position = UDim2.fromOffset(0, topOffset),
				Bg = UIKit.Theme.PaperAlt,
				Pad = 8,
				ListGap = 8,
				Parent = stage,
			})
			local orderIdx = 0
			for _, bId in ipairs(Boards.Order) do
				local bp = comp.blueprints and comp.blueprints[bId]
				if bp then
					orderIdx += 1
					local row = h.makeBox({
						Size = UDim2.new(1, 0, 0, 48),
						Bg = UIKit.Theme.Paper,
						StrokeCol = UIKit.Theme.GreenDark,
						Pad = { 10, 6 },
						LayoutOrder = orderIdx,
						Parent = bpScroll,
					})
					h.makeLbl({
						Text = string.format("%s · Gen %d · Оценка %d (%s)%s", bp.boardName, bp.gen or 1, bp.score or 0, bp.quality or "Good", if (bp.gen or 1) < genLv then string.format(" [Устарел -> Gen %d]", genLv) else ""),
						Size = UDim2.new(0.56, 0, 1, 0),
						Color = if (bp.gen or 1) < genLv then UIKit.Theme.Primary else UIKit.Theme.Ink,
						Font = UIKit.FontBold,
						TextSize = 12,
						Parent = row,
					})
					h.makeLbl({
						Text = string.format("Perf %d · %d°C · %d дБ · КПД %d%% · Себест. %s", bp.perfIndex or 0, bp.tempC or 0, bp.noiseDb or 0, bp.efficiencyPct or 0, UIKit.FormatMoney(bp.unitCost)),
						Size = UDim2.new(0.44, 0, 1, 0),
						Position = UDim2.fromScale(0.56, 0),
						AlignX = Enum.TextXAlignment.Right,
						Color = UIKit.Theme.InkMuted,
						Font = UIKit.FontMono,
						TextSize = 11,
						Parent = row,
					})
				end
			end
			if orderIdx == 0 then
				h.makeLbl({
					Text = "Пока нет серийных чертежей. Соберите любое устройство на 3D-верстаке и пройдите Тест ЛБП [7].",
					Size = UDim2.new(1, 0, 0, 32),
					Color = UIKit.Theme.InkMuted,
					TextSize = 12,
					LayoutOrder = 1,
					Parent = bpScroll,
				})
			end
			return

		elseif rdSubMode == "Complexes" then
			local cxScroll = h.makeScrollPane({
				Name = "ComplexesScroll",
				Size = UDim2.new(1, 0, 1, -topOffset),
				Position = UDim2.fromOffset(0, topOffset),
				Bg = UIKit.Theme.PaperAlt,
				Pad = 8,
				ListGap = 8,
				Parent = stage,
			})
			local infoCard = h.makeBox({
				Size = UDim2.new(1, 0, 0, 42),
				Bg = UIKit.Theme.Paper,
				StrokeCol = UIKit.Theme.BorderPaper,
				Pad = { 10, 6 },
				LayoutOrder = 0,
				Parent = cxScroll,
			})
			h.makeLbl({
				Text = string.format("Научная инфраструктура · Мест в лабораториях: %d/%d (2 базовых + %d в комплексах) · Скорость: x%.2f (%d RP/с) · Содержание раз в 120с.", sciCnt, labSeats, math.max(0, labSeats - 2), cMult, rpSec),
				Size = UDim2.fromScale(1, 1),
				Color = if overcrowded then UIKit.Theme.RedDark else UIKit.Theme.InkMuted,
				TextSize = 11,
				Parent = infoCard,
			})
			for cIdx, cx in ipairs(WorldMarkets.ResearchComplexes or {}) do
				local isBuilt = complexes[cx.Id] == true
				local canAfford = (st.cash or 0) >= cx.Cost
				local card = h.makeBox({
					Name = "ComplexCard_" .. cx.Id,
					Size = UDim2.new(1, 0, 0, 92),
					Bg = if isBuilt then Color3.fromRGB(224, 240, 228) else UIKit.Theme.Paper,
					StrokeCol = if isBuilt then UIKit.Theme.GreenDark else UIKit.Theme.BorderPaper,
					Pad = 10,
					LayoutOrder = cIdx,
					Parent = cxScroll,
				})
				h.makeLbl({
					Text = string.format("%s %s · +%d мест · +%d%% скорости · -$%d / 120с", cx.Icon or "[+]", cx.Name, cx.Seats or 0, math.round((cx.SpeedBonus or 0) * 100), cx.Upkeep or 0),
					Size = UDim2.new(1, -172, 0, 22),
					Font = UIKit.FontBold,
					TextSize = 13,
					Color = UIKit.Theme.Ink,
					Parent = card,
				})
				h.makeLbl({
					Text = cx.Desc,
					Size = UDim2.new(1, -172, 0, 42),
					Position = UDim2.fromOffset(0, 26),
					TextSize = 11,
					Color = UIKit.Theme.InkMuted,
					Parent = card,
				})
				h.makeBtn({
					Name = "BuildComplexBtn_" .. cx.Id,
					Text = if isBuilt then "ПОСТРОЕН ✓" else ("Построить · " .. UIKit.FormatMoney(cx.Cost)),
					Size = UDim2.fromOffset(156, 32),
					Position = UDim2.new(1, 0, 0.5, 0),
					AnchorPoint = Vector2.new(1, 0.5),
					Bg = if isBuilt then UIKit.Theme.GreenDark elseif canAfford then UIKit.Theme.Primary else UIKit.Theme.Chrome,
					Color = if isBuilt or canAfford then UIKit.Theme.Text else UIKit.Theme.InkMuted,
					Disabled = isBuilt or not canAfford,
					TextSize = 11,
					OnClick = function()
						h.invoke("BuildResearchComplex", { complexId = cx.Id })
					end,
					Parent = card,
				})
			end
			return

		elseif rdSubMode == "Endless" then
			local endScroll = h.makeScrollPane({
				Name = "EndlessScroll",
				Size = UDim2.new(1, 0, 1, -topOffset),
				Position = UDim2.fromOffset(0, topOffset),
				Bg = UIKit.Theme.PaperAlt,
				Pad = 8,
				ListGap = 8,
				Parent = stage,
			})
			local hasA8 = unlocked.angstrom_a8 == true
			local hasAi = complexes.ai_superlab == true
			local gateOk = hasA8 and hasAi
			local gateBox = h.makeBox({
				Size = UDim2.new(1, 0, 0, 48),
				Bg = if gateOk then Color3.fromRGB(224, 240, 228) else Color3.fromRGB(250, 240, 232),
				StrokeCol = if gateOk then UIKit.Theme.GreenDark else UIKit.Theme.Primary,
				Pad = { 10, 6 },
				LayoutOrder = 0,
				Parent = endScroll,
			})
			h.makeLbl({
				Text = if gateOk
					then string.format("ДОСТУП ОТКРЫТ: Бесконечные прорывы Mk.N усиливают все ваши чертежи и повышают Gen! Текущая скорость: %d RP/с.", rpSec)
					else string.format("ДЛЯ ОТКРЫТИЯ НУЖНЫ: %s «Техпроцесс 8 Å (Ангстрем)» · %s Комплекс «ИИ-суперкомпьютер НИОКР»", if hasA8 then "✓" else "[x]", if hasAi then "✓" else "[x]"),
				Size = UDim2.fromScale(1, 1),
				Font = UIKit.FontBold,
				TextSize = 11,
				Color = if gateOk then UIKit.Theme.GreenDark else UIKit.Theme.Primary,
				Parent = gateBox,
			})
			for eIdx, proj in ipairs(WorldMarkets.EndlessProjects or {}) do
				local curLv = endlessLevels[proj.Id] or 0
				local nextLv = curLv + 1
				local cost = math.round(proj.BaseCost * (proj.CostMult ^ (nextLv - 1)))
				local workRP = math.round(proj.BaseRP * (proj.RPMult ^ (nextLv - 1)))
				local reqSci = proj.ReqScientists or 3
				local reqCx = proj.ReqComplex and WorldMarkets.ComplexById and WorldMarkets.ComplexById[proj.ReqComplex]
				local hasSci = sciCnt >= reqSci
				local hasCx = (not proj.ReqComplex) or (complexes[proj.ReqComplex] == true)
				local canAfford = (st.cash or 0) >= cost
				local isBusy = (act ~= nil)
				local canStart = gateOk and (not isBusy) and hasSci and hasCx and (rpSec > 0) and canAfford
				local estSec = if rpSec > 0 then math.max(1, math.ceil(workRP / rpSec)) else 0

				local card = h.makeBox({
					Name = "EndlessCard_" .. proj.Id,
					Size = UDim2.new(1, 0, 0, 96),
					Bg = UIKit.Theme.Paper,
					StrokeCol = if canStart then UIKit.Theme.Accent else UIKit.Theme.BorderPaper,
					Pad = 10,
					LayoutOrder = eIdx,
					Parent = endScroll,
				})
				h.makeLbl({
					Text = string.format("%s · Уровень Mk.%d → Mk.%d", proj.Name, curLv, nextLv),
					Size = UDim2.new(1, -184, 0, 20),
					Font = UIKit.FontBold,
					TextSize = 13,
					Color = UIKit.Theme.Ink,
					Parent = card,
				})
				h.makeLbl({
					Text = proj.Desc,
					Size = UDim2.new(1, -184, 0, 32),
					Position = UDim2.fromOffset(0, 22),
					TextSize = 11,
					Color = UIKit.Theme.InkMuted,
					Parent = card,
				})
				h.makeLbl({
					Text = string.format("%s Учёные: %d/%d · %s %s · Объём: %d RP (~%d с)", if hasSci then "✓" else "[x]", sciCnt, reqSci, if hasCx then "✓" else "[x]", if reqCx then reqCx.Name else "Без комплекса", workRP, estSec),
					Size = UDim2.new(1, -184, 0, 18),
					Position = UDim2.fromOffset(0, 56),
					Font = UIKit.FontMono,
					TextSize = 10,
					Color = if hasSci and hasCx then UIKit.Theme.Accent else UIKit.Theme.RedDark,
					Parent = card,
				})
				h.makeBtn({
					Name = "StartEndlessBtn_" .. proj.Id,
					Text = if isBusy then "Занято НИОКР" else string.format("Запустить Mk.%d (%s)", nextLv, UIKit.FormatMoney(cost)),
					Size = UDim2.fromOffset(170, 34),
					Position = UDim2.new(1, 0, 0.5, 0),
					AnchorPoint = Vector2.new(1, 0.5),
					Bg = if canStart then UIKit.Theme.Primary else UIKit.Theme.Chrome,
					Color = if canStart then UIKit.Theme.Text else UIKit.Theme.InkMuted,
					Disabled = not canStart,
					TextSize = 11,
					OnClick = function()
						h.invoke("StartEndlessResearch", { projId = proj.Id })
					end,
					Parent = card,
				})
			end
			return
		end

		-- Interactive Tech Tree Viewport (left) + Inspector (right 268px)
		local viewport = h.makeBox({
			Name = "TechTreeViewport",
			Size = UDim2.new(1, -276, 1, -topOffset),
			Position = UDim2.fromOffset(0, topOffset),
			Bg = Color3.fromRGB(224, 219, 209),
			StrokeCol = UIKit.Theme.BorderPaper,
			Clips = true,
			Parent = stage,
		})
		viewport.Active = true

		local vpTopBar = Instance.new("Frame")
		vpTopBar.BorderSizePixel = 0
		vpTopBar.BackgroundColor3 = Color3.fromRGB(214, 208, 198)
		vpTopBar.Size = UDim2.new(1, 0, 0, 26)
		vpTopBar.ZIndex = 5
		vpTopBar.Parent = viewport

		h.makeLbl({
			Text = "ЛКМ + перетаскивание — сдвиг · Колёсико — масштаб",
			Size = UDim2.new(1, -172, 1, 0),
			Position = UDim2.fromOffset(8, 0),
			Color = UIKit.Theme.InkMuted,
			Font = UIKit.FontMono,
			TextSize = 10,
			ZIndex = 6,
			Parent = vpTopBar,
		})

		local toolBtns = h.makeRow(vpTopBar, 1, 4)
		toolBtns.Size = UDim2.fromOffset(164, 24)
		toolBtns.Position = UDim2.new(1, -4, 0.5, 0)
		toolBtns.AnchorPoint = Vector2.new(1, 0.5)
		toolBtns.ZIndex = 6
		UIKit.MakeList(toolBtns, 4, Enum.FillDirection.Horizontal).HorizontalAlignment = Enum.HorizontalAlignment.Right

		local zoomLbl = h.makeLbl({
			Text = string.format("%d%%", math.round(zoomScale * 100)),
			Size = UDim2.fromOffset(38, 22),
			Color = UIKit.Theme.Ink,
			Font = UIKit.FontMono,
			TextSize = 10,
			AlignX = Enum.TextXAlignment.Center,
			LayoutOrder = 2,
			ZIndex = 6,
			Parent = toolBtns,
		})

		local graphScaleObj: UIScale? = nil
		local graphCanvasRef: Frame? = nil

		local function applyTransform()
			if graphScaleObj then
				graphScaleObj.Scale = zoomScale
			end
			if graphCanvasRef then
				graphCanvasRef.Position = UDim2.fromOffset(panX, panY)
			end
			zoomLbl.Text = string.format("%d%%", math.round(zoomScale * 100))
		end

		h.makeBtn({
			Name = "ZoomOutBtn",
			Text = "−",
			Size = UDim2.fromOffset(22, 22),
			Bg = UIKit.Theme.Paper,
			Color = UIKit.Theme.Ink,
			StrokeCol = UIKit.Theme.BorderPaper,
			TextSize = 12,
			LayoutOrder = 1,
			OnClick = function()
				zoomScale = math.clamp(zoomScale - 0.10, 0.45, 1.35)
				applyTransform()
			end,
			Parent = toolBtns,
		})
		h.makeBtn({
			Name = "ZoomInBtn",
			Text = "+",
			Size = UDim2.fromOffset(22, 22),
			Bg = UIKit.Theme.Paper,
			Color = UIKit.Theme.Ink,
			StrokeCol = UIKit.Theme.BorderPaper,
			TextSize = 12,
			LayoutOrder = 3,
			OnClick = function()
				zoomScale = math.clamp(zoomScale + 0.10, 0.45, 1.35)
				applyTransform()
			end,
			Parent = toolBtns,
		})
		h.makeBtn({
			Name = "CenterTreeBtn",
			Text = "Центр",
			Size = UDim2.fromOffset(52, 22),
			Bg = UIKit.Theme.Paper,
			Color = UIKit.Theme.Ink,
			StrokeCol = UIKit.Theme.BorderPaper,
			TextSize = 10,
			LayoutOrder = 4,
			OnClick = function()
				panX = 12
				panY = 30
				zoomScale = 0.72
				applyTransform()
			end,
			Parent = toolBtns,
		})

		local canvas = Instance.new("Frame")
		canvas.Name = "TechGraphCanvas"
		canvas.BackgroundTransparency = 1
		canvas.Size = UDim2.fromOffset(1480, 500)
		canvas.Position = UDim2.fromOffset(panX, panY)
		canvas.Parent = viewport
		graphCanvasRef = canvas

		local uiScale = Instance.new("UIScale")
		uiScale.Scale = zoomScale
		uiScale.Parent = canvas
		graphScaleObj = uiScale

		local NODE_W = 166
		local NODE_H = 74

		local function isNodeAvailable(node)
			if unlocked[node.Id] then return false end
			for _, preId in ipairs(node.Prereqs or {}) do
				if not unlocked[preId] then
					return false
				end
			end
			return true
		end

		-- Draw orthogonal 2px prerequisite connectors
		for _, node in ipairs(WorldMarkets.TechTree or {}) do
			for _, preId in ipairs(node.Prereqs or {}) do
				local pNode = WorldMarkets.TechById and WorldMarkets.TechById[preId]
				if pNode then
					local x1 = pNode.X + NODE_W
					local y1 = pNode.Y + math.floor(NODE_H / 2)
					local x2 = node.X
					local y2 = node.Y + math.floor(NODE_H / 2)
					local midX = math.floor((x1 + x2) / 2)
					local lineCol = if unlocked[node.Id] and unlocked[preId]
						then UIKit.Theme.GreenDark
						elseif unlocked[preId]
						then UIKit.Theme.Accent
						else Color3.fromRGB(165, 159, 148)

					local seg1 = Instance.new("Frame")
					seg1.BorderSizePixel = 0
					seg1.BackgroundColor3 = lineCol
					seg1.Position = UDim2.fromOffset(x1, y1 - 1)
					seg1.Size = UDim2.fromOffset(math.max(2, midX - x1), 2)
					seg1.ZIndex = 1
					seg1.Parent = canvas

					if math.abs(y2 - y1) > 1 then
						local topY = math.min(y1, y2)
						local hVert = math.abs(y2 - y1) + 2
						local seg2 = Instance.new("Frame")
						seg2.BorderSizePixel = 0
						seg2.BackgroundColor3 = lineCol
						seg2.Position = UDim2.fromOffset(midX - 1, topY)
						seg2.Size = UDim2.fromOffset(2, hVert)
						seg2.ZIndex = 1
						seg2.Parent = canvas
					end

					local seg3 = Instance.new("Frame")
					seg3.BorderSizePixel = 0
					seg3.BackgroundColor3 = lineCol
					seg3.Position = UDim2.fromOffset(midX, y2 - 1)
					seg3.Size = UDim2.fromOffset(math.max(2, x2 - midX), 2)
					seg3.ZIndex = 1
					seg3.Parent = canvas
				end
			end
		end

		-- Draw clickable node cards
		for _, node in ipairs(WorldMarkets.TechTree or {}) do
			local isUnlocked = unlocked[node.Id] == true
			local isWorking = (act ~= nil) and (act.kind == "tree") and (act.id == node.Id)
			local isAvail = isNodeAvailable(node)
			local isSelected = (selectedNodeId == node.Id)
			local branchInfo = WorldMarkets.Branches and WorldMarkets.Branches[node.Branch]
			local branchRgb = branchInfo and branchInfo.Color or { 43, 91, 132 }
			local branchCol = Color3.fromRGB(branchRgb[1], branchRgb[2], branchRgb[3])

			local cardBg = if isUnlocked
				then Color3.fromRGB(217, 238, 222)
				elseif isWorking
				then Color3.fromRGB(224, 236, 248)
				elseif isAvail
				then UIKit.Theme.Paper
				else UIKit.Theme.Chrome
			local strokeCol = if isSelected
				then UIKit.Theme.Primary
				elseif isUnlocked
				then UIKit.Theme.GreenDark
				elseif isWorking
				then UIKit.Theme.Accent
				elseif isAvail
				then UIKit.Theme.Accent
				else UIKit.Theme.BorderPaper

			local nodeBtn = Instance.new("TextButton")
			nodeBtn.Name = "TechNode_" .. node.Id
			nodeBtn.Text = ""
			nodeBtn.AutoButtonColor = false
			nodeBtn.BorderSizePixel = 0
			nodeBtn.BackgroundColor3 = cardBg
			nodeBtn.Position = UDim2.fromOffset(node.X, node.Y)
			nodeBtn.Size = UDim2.fromOffset(NODE_W, NODE_H)
			nodeBtn.ZIndex = 2
			nodeBtn.Parent = canvas

			local stStroke = Instance.new("UIStroke")
			stStroke.Thickness = if isSelected then 2 else 1
			stStroke.Color = strokeCol
			stStroke.Parent = nodeBtn

			-- Branch color header bar
			local hdrStrip = Instance.new("Frame")
			hdrStrip.BorderSizePixel = 0
			hdrStrip.BackgroundColor3 = if isUnlocked then UIKit.Theme.GreenDark else branchCol
			hdrStrip.Size = UDim2.new(1, 0, 0, 4)
			hdrStrip.ZIndex = 3
			hdrStrip.Parent = nodeBtn

			h.makeLbl({
				Text = node.Name,
				Size = UDim2.new(1, -12, 0, 32),
				Position = UDim2.fromOffset(6, 7),
				Font = UIKit.FontBold,
				TextSize = 11,
				Color = UIKit.Theme.Ink,
				ZIndex = 3,
				Parent = nodeBtn,
			})

			local tierPrefix = if node.Tier == "Complex"
				then ("КМП " .. tostring(node.ReqScientists or 2))
				elseif node.Tier == "Team"
				then ("КОМ " .. tostring(node.ReqScientists or 1))
				else "САМ"
			local footTxt = if isUnlocked
				then "ИЗУЧЕНО ✓"
				elseif isWorking
				then string.format("ИДЁТ %d/%d RP", math.floor(act.progressRP or 0), act.totalRP or 1)
				elseif isAvail
				then string.format("%s · $%d", tierPrefix, node.Cost)
				else string.format("[x] %s · $%d", tierPrefix, node.Cost)
			local footCol = if isUnlocked
				then UIKit.Theme.GreenDark
				elseif isWorking
				then UIKit.Theme.Accent
				elseif isAvail and (st.cash or 0) >= node.Cost
				then UIKit.Theme.Primary
				elseif isAvail
				then UIKit.Theme.Accent
				else UIKit.Theme.InkMuted
			h.makeLbl({
				Text = footTxt,
				Size = UDim2.new(1, -12, 0, 18),
				Position = UDim2.fromOffset(6, 48),
				Font = UIKit.FontMono,
				TextSize = 10,
				Color = footCol,
				ZIndex = 3,
				Parent = nodeBtn,
			})

			nodeBtn.MouseButton1Click:Connect(function()
				selectedNodeId = node.Id
				h.requestRender()
			end)
		end

		-- Pan & wheel zoom inside viewport cleanly isolated from window dragging
		local dragging = false
		local dragStartPos = Vector2.zero
		local panStartX, panStartY = panX, panY

		viewport.InputBegan:Connect(function(inp)
			if inp.UserInputType == Enum.UserInputType.MouseButton1 or inp.UserInputType == Enum.UserInputType.MouseButton2 then
				dragging = true
				dragStartPos = UserInputService:GetMouseLocation()
				panStartX, panStartY = panX, panY
			end
		end)
		viewport.MouseWheelForward:Connect(function()
			zoomScale = math.clamp(zoomScale + 0.08, 0.45, 1.35)
			applyTransform()
		end)
		viewport.MouseWheelBackward:Connect(function()
			zoomScale = math.clamp(zoomScale - 0.08, 0.45, 1.35)
			applyTransform()
		end)

		local connChanged = UserInputService.InputChanged:Connect(function(inp)
			if dragging and inp.UserInputType == Enum.UserInputType.MouseMovement then
				local cur = UserInputService:GetMouseLocation()
				local delta = cur - dragStartPos
				panX = math.clamp(panStartX + delta.X, -1100, 140)
				panY = math.clamp(panStartY + delta.Y, -340, 140)
				canvas.Position = UDim2.fromOffset(panX, panY)
			end
		end)
		local connEnded = UserInputService.InputEnded:Connect(function(inp)
			if inp.UserInputType == Enum.UserInputType.MouseButton1 or inp.UserInputType == Enum.UserInputType.MouseButton2 then
				dragging = false
			end
		end)
		viewport.Destroying:Connect(function()
			connChanged:Disconnect()
			connEnded:Disconnect()
		end)

		-- Right Inspector Panel
		local inspector = h.makeBox({
			Name = "TechInspector",
			Size = UDim2.new(0, 268, 1, -topOffset),
			Position = UDim2.new(1, 0, 0, topOffset),
			AnchorPoint = Vector2.new(1, 0),
			Bg = UIKit.Theme.PaperAlt,
			StrokeCol = UIKit.Theme.BorderPaper,
			Pad = 10,
			Parent = stage,
		})

		local selNode = (WorldMarkets.TechById and WorldMarkets.TechById[selectedNodeId]) or (WorldMarkets.TechTree and WorldMarkets.TechTree[1])
		if selNode then
			local branchInfo = WorldMarkets.Branches and WorldMarkets.Branches[selNode.Branch]
			local isUnlocked = unlocked[selNode.Id] == true
			local isWorking = (act ~= nil) and (act.kind == "tree") and (act.id == selNode.Id)
			local isAvail = isNodeAvailable(selNode)
			local reqSci = selNode.ReqScientists or 0
			local hasSci = sciCnt >= reqSci
			local reqCx = selNode.ReqComplex and WorldMarkets.ComplexById and WorldMarkets.ComplexById[selNode.ReqComplex]
			local hasCx = (not selNode.ReqComplex) or (complexes[selNode.ReqComplex] == true)
			local reqBps = selNode.ReqBlueprints or 0
			local hasBps = bpCount >= reqBps
			local reqBpGen = selNode.ReqBlueprintGen or 0
			local hasBpGen = maxBpGen >= reqBpGen
			local workRP = selNode.WorkRP or 0
			local canAfford = (st.cash or 0) >= selNode.Cost
			local otherBusy = (workRP > 0) and (act ~= nil) and (not isWorking)
			local speedOk = (workRP == 0) or (rpSec > 0)

			local tierTitle = if selNode.Tier == "Complex"
				then "КОМПЛЕКС"
				elseif selNode.Tier == "Team"
				then "КОМАНДА НИОКР"
				else "САМОСТОЯТЕЛЬНО"

			h.makeLbl({
				Text = string.format("%s · %s", string.upper((branchInfo and branchInfo.Name) or selNode.Branch), tierTitle),
				Size = UDim2.new(1, 0, 0, 16),
				Font = UIKit.FontMono,
				TextSize = 10,
				Color = UIKit.Theme.Accent,
				Parent = inspector,
			})
			h.makeLbl({
				Text = selNode.Name,
				Size = UDim2.new(1, 0, 0, 34),
				Position = UDim2.fromOffset(0, 18),
				Font = UIKit.FontBold,
				TextSize = 14,
				Color = UIKit.Theme.Ink,
				Parent = inspector,
			})
			h.makeLbl({
				Text = selNode.Desc,
				Size = UDim2.new(1, 0, 0, 48),
				Position = UDim2.fromOffset(0, 54),
				TextSize = 11,
				Color = UIKit.Theme.InkMuted,
				Parent = inspector,
			})
			h.makeLbl({
				Text = "Эффект: " .. formatEffects(selNode.Effects),
				Size = UDim2.new(1, 0, 0, 32),
				Position = UDim2.fromOffset(0, 104),
				Font = UIKit.FontBold,
				TextSize = 11,
				Color = UIKit.Theme.GreenDark,
				Parent = inspector,
			})

			local preLines = {}
			for _, preId in ipairs(selNode.Prereqs or {}) do
				local preNode = WorldMarkets.TechById[preId]
				local mark = if unlocked[preId] then "✓ " else "[x] "
				table.insert(preLines, mark .. (preNode and preNode.Name or preId))
			end
			h.makeLbl({
				Text = "Узлы: " .. (if #preLines > 0 then table.concat(preLines, ", ") else "Нет (корень)"),
				Size = UDim2.new(1, 0, 0, 34),
				Position = UDim2.fromOffset(0, 138),
				Font = UIKit.FontMono,
				TextSize = 10,
				Color = UIKit.Theme.Ink,
				Parent = inspector,
			})

			local reqLines = {}
			if reqSci > 0 then
				table.insert(reqLines, string.format("%s Учёные НИОКР: %d / %d", if hasSci then "✓" else "[x]", sciCnt, reqSci))
			else
				table.insert(reqLines, "✓ Можно изучить лично")
			end
			if reqCx then
				table.insert(reqLines, string.format("%s Комплекс: %s", if hasCx then "✓" else "[x]", reqCx.Name))
			end
			if reqBps > 0 then
				table.insert(reqLines, string.format("%s Чертежей с верстака: %d / %d", if hasBps then "✓" else "[x]", bpCount, reqBps))
			end
			if reqBpGen > 0 then
				table.insert(reqLines, string.format("%s Чертёж поколения: Gen %d / %d", if hasBpGen then "✓" else "[x]", maxBpGen, reqBpGen))
			end
			if workRP > 0 then
				local etaStr = if rpSec > 0 then string.format("~%d сек. при %d RP/с", math.max(1, math.ceil(workRP / rpSec)), rpSec) else "0 RP/с (пауза)"
				table.insert(reqLines, string.format("Объём: %d RP (%s)", workRP, etaStr))
			else
				table.insert(reqLines, "Время: мгновенно")
			end
			h.makeLbl({
				Text = table.concat(reqLines, "\n"),
				Size = UDim2.new(1, 0, 0, 74),
				Position = UDim2.fromOffset(0, 174),
				Font = UIKit.FontMono,
				TextSize = 10,
				Color = if hasSci and hasCx and hasBps and hasBpGen then UIKit.Theme.Ink else UIKit.Theme.RedDark,
				Parent = inspector,
			})

			local canStudy = (not isUnlocked) and (not isWorking) and (not otherBusy) and isAvail and hasSci and hasCx and hasBps and hasBpGen and speedOk and canAfford
			local actionBtnText = if isUnlocked
				then "Уже изучено ✓"
				elseif isWorking
				then "В процессе НИОКР..."
				elseif not isAvail
				then "Изучите прошлый узел"
				elseif otherBusy
				then "Занято другим проектом"
				elseif not hasSci
				then string.format("Нужно %d× Инженер НИОКР", reqSci)
				elseif not hasCx
				then "Постройте комплекс"
				elseif not hasBps
				then string.format("Нужно %d чертежей", reqBps)
				elseif not hasBpGen
				then string.format("Нужен чертёж Gen %d+", reqBpGen)
				elseif workRP > 0
				then ("Запустить НИОКР · " .. UIKit.FormatMoney(selNode.Cost))
				else ("Изучить · " .. UIKit.FormatMoney(selNode.Cost))

			h.makeBtn({
				Name = "ResearchNodeBtn",
				Text = actionBtnText,
				Size = UDim2.new(1, 0, 0, 34),
				Position = UDim2.fromScale(0, 1),
				AnchorPoint = Vector2.new(0, 1),
				Bg = if isUnlocked then UIKit.Theme.GreenDark elseif isWorking then UIKit.Theme.Accent elseif canStudy then UIKit.Theme.Primary else UIKit.Theme.Chrome,
				Color = if isUnlocked or isWorking or canStudy then UIKit.Theme.Text else UIKit.Theme.InkMuted,
				Disabled = not canStudy,
				TextSize = 11,
				OnClick = function()
					h.invoke("ResearchTechNode", { nodeId = selNode.Id })
				end,
				Parent = inspector,
			})
		end
	end
end

return CompetitionApp
