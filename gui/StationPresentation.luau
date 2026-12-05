local Players=game:GetService("Players")
local Run=game:GetService("RunService")
local Tween=game:GetService("TweenService")
local Motion={}
local seat, optics
local started,strokeKind=0,""

local function ease(a)
	a=math.clamp(a,0,1)
	return a*a*(3-2*a)
end

local function release()
	local s=seat
	if not s then return end
	Run:UnbindFromRenderStep("WorkshopSeatMotion")
	if s.armTween then s.armTween:Cancel() end
	if s.arm and s.arm.Parent then s.arm.C0=s.armRest end
	if s.native then seat=nil;return end
	s.chair:PivotTo(s.home)
	if s.root.Parent and s.hum.Health>0 then
		s.root.CFrame=s.before
		s.root.Anchored=s.anchored
		s.hum.Sit=s.sitting
		s.hum.AutoRotate=s.rotate
	end
	seat=nil
end

function Motion.Enter(kind, destination, fov)
	if seat and seat.kind==kind and not seat.exiting then return end
	release()
	local ws=require(script.Parent.WorkshopContext).Get()
	local pc=kind=="PC"
	local chair=if pc then ws.OrderPC.OfficeChair else ws.WorkbenchStation.WorkbenchUpgrade.WorkshopStool
	local char=Players.LocalPlayer.Character
	local hum=char and char:FindFirstChildOfClass("Humanoid")
	local root=char and char:FindFirstChild("HumanoidRootPart")
	if not hum or not root then return end
	local home=chair:GetPivot()
	local target=if pc then ws.OrderPC.PCCamFocus.Position else ws.WorkbenchStation.BoardAnchor.Position
	local forward=(Vector3.new(target.X,home.Y,target.Z)-home.Position).Unit
	local sitY=if pc then ws.OrderPC.PCCamPos.Position.Y-1.22 else chair.Stool_Seat.Position.Y+chair.Stool_Seat.Size.Y*.5+.83
	local center=Vector3.new(home.X,sitY,home.Z)
	local side=forward:Cross(Vector3.yAxis)
	local seated=CFrame.lookAt(center,center+forward)
	local pulled=seated-forward*.63
	local observer=CFrame.lookAt(center+side*3.5-forward*2.0+Vector3.yAxis*2.1,center+Vector3.yAxis*.58)
	local final=destination or if pc then CFrame.lookAt(ws.OrderPC.PCCamPos.Position,target) else CFrame.lookAt(target+Vector3.new(0,2.8,1.2),target)
	local cam=workspace.CurrentCamera
	local s={chair=chair,home=home,root=root,hum=hum,before=root.CFrame,anchored=root.Anchored,sitting=hum.Sit,rotate=hum.AutoRotate,
		start=os.clock(),transition=true,kind=kind}
	seat=s
 s.native=chair:FindFirstChild("SittingSurface")~=nil
 if not s.native then root.Anchored=true;hum.AutoRotate=false end
	local startCam=cam.CFrame
	local startFov=cam.FieldOfView
	Run:BindToRenderStep("WorkshopSeatMotion",Enum.RenderPriority.Last.Value,function()
		if not root.Parent or hum.Health<=0 then release();return end
		if not s.transition then return end
		local t=os.clock()-s.start
		local pull=ease(t/.28)*(1-ease((t-.60)/.44))
		if not s.native then
		chair:PivotTo(home-forward*(.63*pull))
		root.CFrame=s.before:Lerp(pulled+Vector3.yAxis*.78,ease(t/.35)):Lerp(pulled,ease((t-.29)/.31)):Lerp(seated,ease((t-.60)/.44))
		if t>.36 and not s.didSit then s.didSit=true;hum.Sit=true end
		end
		if fov then cam.FieldOfView=startFov+(fov-startFov)*ease(t/1.13) end
		cam.CFrame=startCam:Lerp(observer,ease(t/.29)):Lerp(final,ease((t-.59)/.54))
		if t>=1.14 then s.transition=false end
	end)
end

function Motion.Entering() return seat and seat.transition end
function Motion.Exit(kind)
	local s=seat
	if not s or s.kind~=kind or s.exiting then return end
	s.exiting=true
 if s.native then
  release()
  game.ReplicatedStorage:WaitForChild("WorkshopSeating"):InvokeServer(nil,"Leave")
  return
 end
 Run:UnbindFromRenderStep("WorkshopSeatMotion")
	s.transition=true
	local seatFrame=s.root.CFrame
	local away=-seatFrame.LookVector
	local chairStart=s.chair:GetPivot()
	local elapsed=0
	Run:BindToRenderStep("WorkshopSeatMotion",Enum.RenderPriority.Last.Value,function(dt)
		if not s.root.Parent or s.hum.Health<=0 then release();return end
		elapsed+=dt
		local pull=ease(elapsed/.22)
		s.chair:PivotTo(chairStart:Lerp(s.home+away*.46,pull):Lerp(s.home,ease((elapsed-.34)/.26)))
		if elapsed>.18 then s.hum.Sit=false end
		local rise=seatFrame+away*(.46*pull)+Vector3.yAxis*(.68*ease((elapsed-.16)/.20))
		s.root.CFrame=rise:Lerp(s.before,ease((elapsed-.33)/.29))
		if elapsed>=.62 then release() end
	end)
end

function Motion.Scoping() return optics and optics.moving end
function Motion.ResetScope()
	if not optics then return end
	Run:UnbindFromRenderStep("WorkshopScopeCarry")
	optics.rig:PivotTo(optics.home)
	for _,p in optics.rig:GetChildren() do if p:IsA("BasePart") then p.LocalTransparencyModifier=0 end end
	if optics.hands then optics.hands:Destroy() end
	optics=nil
end
function Motion.Scope(enabled,boardPosition)
	local ws=require(script.Parent.WorkshopContext).Get().WorkbenchStation
	local rig=ws.StereoMicroscope
	if not optics then optics={rig=rig,home=rig:GetPivot()} end
	local o=optics
	if o.moving then return end
	o.moving=true
	local from=rig:GetPivot()
	local board=boardPosition or ws.BoardAnchor.Position
	local offset=rig:GetAttribute("WorkingOffset") or Vector3.new(-.7,-.003,0)
	local to=if enabled then CFrame.new(board+offset) else o.home
	local cam=workspace.CurrentCamera
	local initial=cam.CFrame
	local initialFov=cam.FieldOfView
	local mid=(from.Position+to.Position)*.5+Vector3.new(.22,.45,0)
	local view=CFrame.lookAt(mid+Vector3.new(.04,1.2,1.94),mid)
	local character=Players.LocalPlayer.Character
	if not character then o.moving=false;return end
	local archivable=character.Archivable
	character.Archivable=true
	local model=character:Clone()
	character.Archivable=archivable
	model.Name="MicroscopeCarryHands"
	local palms={}
	local wear={}
	for _,item in model:GetChildren() do
		if item:IsA("Accessory") then
			local handle=item:FindFirstChild("Handle")
			local weld=handle and handle:FindFirstChild("AccessoryWeld")
			local limb=weld and weld.Part1
			if limb and (limb.Name:find("Hand") or limb.Name:find("Arm")) then
				table.insert(wear,{part=handle,limb=limb})
			else item:Destroy() end
		end
	end
	for _,p in model:GetDescendants() do
		if not p.Parent then continue end
		if p:IsA("LuaSourceContainer") or p:IsA("JointInstance") or p:IsA("Constraint") or p:IsA("Sound") or p:IsA("Tool") or p:IsA("BillboardGui") or p:IsA("ParticleEmitter") then
			p:Destroy()
		elseif p:IsA("BasePart") then
			p.Anchored=true;p.CanQuery=false;p.CanTouch=false;p.CanCollide=false;p.CastShadow=false
			p.LocalTransparencyModifier=1
		elseif p:IsA("Decal") and p.Parent.Name=="Head" then p.Transparency=1 end
	end
	model:ScaleTo(model:GetScale()*.39)
	for _,item in wear do item.offset=item.limb.CFrame:ToObjectSpace(item.part.CFrame) end
	local hum=model:FindFirstChildOfClass("Humanoid")
	if hum then hum.DisplayDistanceType=Enum.HumanoidDisplayDistanceType.None;hum.RequiresNeck=false;hum.EvaluateStateMachine=false end
	for index,side in {"Left","Right"} do
		local chain={}
		for _,name in {side.."Hand",side.."LowerArm",side.."UpperArm",side.." Arm"} do
			local limb=model:FindFirstChild(name)
			if limb then table.insert(chain,limb) end
		end
		palms[index]=chain
	end
	local shown={}
	for _,chain in palms do for _,limb in chain do shown[limb]=true end end
	for _,item in wear do if shown[item.limb] then shown[item.part]=true end end
	for _,p in model:GetDescendants() do if p:IsA("BasePart") and not shown[p] then p.Transparency=1 end end
	model.Parent=workspace;o.hands=model
	for _,p in rig:GetChildren() do if p:IsA("BasePart") then p.LocalTransparencyModifier=0 end end
	local elapsed=0
	Run:BindToRenderStep("WorkshopScopeCarry",Enum.RenderPriority.Last.Value+1,function(dt)
		elapsed+=dt
		local carry=ease((elapsed-.38)/.72)
		local lift=.30*math.sin(math.pi*carry)
		local frame=from:Lerp(to,carry)+Vector3.yAxis*lift
		rig:PivotTo(frame)
		local grip=ease((elapsed-.14)/.23)*(1-ease((elapsed-1.10)/.23))
		for i,chain in palms do
			local sign=if i==1 then -1 else 1
			local side=if i==1 then "Left" else "Right"
			local gripPoint=frame:PointToWorldSpace(Vector3.new(sign*(.245+.38*(1-grip)),.115-.08*(1-grip),.07+.62*(1-grip)))
			local joint=gripPoint
			for j,limb in chain do
				local wrist=limb:FindFirstChild(side.."WristRigAttachment")
				local elbow=limb:FindFirstChild(side.."ElbowRigAttachment")
				local shoulder=limb:FindFirstChild(side.."ShoulderRigAttachment")
				local distal=if j==3 and elbow then elbow.Position elseif j==2 and wrist then wrist.Position else Vector3.new(0,-limb.Size.Y*.49,0)
				local proximal=if j==1 and wrist then wrist.Position elseif j==3 and shoulder then shoulder.Position elseif elbow then elbow.Position else Vector3.new(0,limb.Size.Y*.49,0)
				local dir=Vector3.new(sign*(if j==1 then .83 elseif j==2 then .81 else .54),if j==3 then .43 else .10,1).Unit
				local function basis(up,across)
					local right=(across-up*across:Dot(up)).Unit
					return CFrame.fromMatrix(Vector3.zero,right,up,right:Cross(up))
				end
				local axis=proximal-distal
				if axis.Magnitude<.001 then axis=Vector3.yAxis*.05 end
				local orient=basis(dir,Vector3.xAxis)*basis(axis.Unit,Vector3.xAxis):Inverse()
				limb.CFrame=CFrame.new(joint)*orient*CFrame.new(-distal)
				limb.LocalTransparencyModifier=1-grip
				joint=limb.CFrame:PointToWorldSpace(proximal)
			end
		end
		for _,item in wear do item.part.CFrame=item.limb.CFrame*item.offset;item.part.LocalTransparencyModifier=1-grip end
		cam.CFrame=initial:Lerp(view,ease(elapsed/.32))
		cam.FieldOfView=initialFov+(48-initialFov)*ease(elapsed/.32)
		if elapsed>=1.34 then
			Run:UnbindFromRenderStep("WorkshopScopeCarry");o.moving=false;model:Destroy();o.hands=nil
			if enabled then for _,p in rig:GetChildren() do if p.Name:sub(1,9)=="Carriage_" then p.LocalTransparencyModifier=1 end end end
		end
	end)
end

function Motion.Lift(model,destination)
	local start=model:GetPivot()
	local elapsed=0
	local conn
	conn=Run.RenderStepped:Connect(function(dt)
		if not model.Parent then conn:Disconnect();return end
		elapsed+=dt
		local a=ease(elapsed/.34)
		local pos=start.Position:Lerp(destination,a)+Vector3.yAxis*(.15*math.sin(math.pi*a))
		model:PivotTo(CFrame.new(pos)*start.Rotation*CFrame.Angles(.13*a,0,0))
		if elapsed>=.34 then conn:Disconnect();model:Destroy() end
	end)
end
function Motion.Action(action)
	started=os.clock()
	strokeKind=action
end
function Motion.Stroke()
	local progress=(os.clock()-started)/.26
	if progress>=1 then return 0,"" end
	return math.sin(math.pi*progress),strokeKind
end
return Motion