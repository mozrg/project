local input=game:GetService("UserInputService")
local context=require(script.Parent.WorkshopContext)
local station,face,center
local registry=game.ReplicatedStorage.Shared.Registry
local boards=require(registry.Boards).List
local models=game.ReplicatedStorage.Shared.Assets.Components
local Mat={pan=Vector3.zero}
local limits={}
local function resolve()
 local room=context.Get()
 if station and station.Parent==room and face and face.Parent then return end
 station=room:WaitForChild("WorkbenchStation")
 face=station:WaitForChild("ServiceMat"):WaitForChild("WorkFace")
 center=face.Position+Vector3.yAxis*(face.Size.Y*.5+.002)
 table.clear(limits)
end
local function range(id)
	if limits[id] then return limits[id] end
	local cfg=boards[id]
	local x,z=0,0
	for _,name in {cfg.AssetName,cfg.CaseComponentId} do
		local model=models:FindFirstChild(name)
		if model then
			local cf,size=model:GetBoundingBox()
			local off=model:GetPivot():PointToObjectSpace(cf.Position)
			local scale=model:GetAttribute("WorldScale") or 1
			x=math.max(x,(math.abs(off.X)+size.X*.5)*scale)
			z=math.max(z,(math.abs(off.Z)+size.Z*.5)*scale)
		end
	end
	local v=Vector2.new(face.Size.X*.5-x-.015,face.Size.Z*.5-z-.015)
	limits[id]=v
	return v
end
function Mat.anchor(board)
 resolve()
	if board and board.matX and board.matZ then
		local d=range(board.boardId)
		return CFrame.new(center+Vector3.new(d.X*board.matX,0,d.Y*board.matZ))
	end
	local p=station.BoardAnchor.Position
	return CFrame.new(p.X,center.Y,p.Z)
end
function Mat.hit(ray,id)
 resolve()
	if math.abs(ray.Direction.Y)<.0001 then return end
	local t=(center.Y-ray.Origin.Y)/ray.Direction.Y
	if t<0 then return end
	local d=ray.Origin+ray.Direction*t-center
	if math.abs(d.X)>face.Size.X*.5 or math.abs(d.Z)>face.Size.Z*.5 then return end
	local limit=range(id)
	local x,z=math.clamp(d.X/limit.X,-1,1),math.clamp(d.Z/limit.Y,-1,1)
	return CFrame.new(center+Vector3.new(x*limit.X,0,z*limit.Y)),x,z
end
function Mat.step(dt,origin,speed)
 resolve()
	if input:GetFocusedTextBox() or game:GetService("GuiService").MenuIsOpen then return end
	local function down(k) return if input:IsKeyDown(k) then 1 else 0 end
	local dir=Vector3.new(down(Enum.KeyCode.D)-down(Enum.KeyCode.A),0,down(Enum.KeyCode.S)-down(Enum.KeyCode.W))
	if dir.Magnitude==0 then return end
	local p=origin+Mat.pan+dir.Unit*dt*speed
	Mat.pan=Vector3.new(math.clamp(p.X,center.X-face.Size.X*.5,center.X+face.Size.X*.5)-origin.X,0,math.clamp(p.Z,center.Z-face.Size.Z*.5,center.Z+face.Size.Z*.5)-origin.Z)
end
function Mat.cancel()
	Mat.mode=nil
	if Mat.ghost then Mat.ghost:Destroy();Mat.ghost=nil end
end
function Mat.previewBuy(id,parent)
	local source=models[boards[id].AssetName]
	local ghost=source:Clone()
	ghost:ScaleTo(source:GetAttribute("WorldScale") or 1)
	for _,p in ghost:GetDescendants() do if p:IsA("BasePart") then p.Anchored=true;p.CanQuery=false;p.CanCollide=false;p.CanTouch=false end end
	ghost:PivotTo(Mat.anchor(nil));ghost.Parent=parent;Mat.ghost=ghost
end
return Mat
