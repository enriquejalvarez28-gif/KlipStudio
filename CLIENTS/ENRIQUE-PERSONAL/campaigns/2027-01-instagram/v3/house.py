# python house.py <scale%> <samples> <out.png>   (needs bpy)
import bpy,sys,math,random
from mathutils import Vector
SC,SA,OUT=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;random.seed(3)
def mat(n,c,r=.5,m=0,tr=0,em=None,es=0,ior=1.45):
    M=bpy.data.materials.new(n);M.use_nodes=True;b=M.node_tree.nodes['Principled BSDF'];I=b.inputs
    I['Base Color'].default_value=(*c,1);I['Roughness'].default_value=r;I['Metallic'].default_value=m;I['Transmission Weight'].default_value=tr;I['IOR'].default_value=ior
    if em:I['Emission Color'].default_value=(*em,1);I['Emission Strength'].default_value=es
    return M
W=mat('white',(.86,.86,.85),.55);PL=mat('plinth',(.90,.90,.90),.35);DK=mat('frame',(.02,.02,.022),.35,.6)
CON=mat('stone',(.55,.54,.52),.6);WARM=mat('warm',(.85,.66,.45),.7);GR=mat('leaf',(.035,.085,.03),.5);TR=mat('trunk',(.30,.23,.17),.85);SO=mat('sofa',(.62,.58,.52),.9);RUG=mat('rug',(.75,.72,.68),.95)
def wood():
    M=mat('wood',(.4,.2,.1),.45);nt=M.node_tree;N=nt.nodes;L=nt.links;b=N['Principled BSDF']
    t=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(9,9,.7);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=2.2;n.inputs['Detail'].default_value=7
    r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.20,.085,.035,1);r.color_ramp.elements[1].color=(.50,.26,.12,1);r.color_ramp.elements[0].position=.3;r.color_ramp.elements[1].position=.72
    L.new(t.outputs['Object'],mp.inputs[0]);L.new(mp.outputs[0],n.inputs[0]);L.new(n.outputs[0],r.inputs[0]);L.new(r.outputs[0],b.inputs['Base Color']);return M
WD=wood()
def glass():
    M=bpy.data.materials.new('glass');M.use_nodes=True;nt=M.node_tree;N=nt.nodes;L=nt.links;N.clear()
    o=N.new('ShaderNodeOutputMaterial');t=N.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(.90,.94,.95,1);g=N.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.01;f=N.new('ShaderNodeFresnel');f.inputs[0].default_value=1.5;m=N.new('ShaderNodeMixShader')
    L.new(f.outputs[0],m.inputs[0]);L.new(t.outputs[0],m.inputs[1]);L.new(g.outputs[0],m.inputs[2]);L.new(m.outputs[0],o.inputs[0]);return M
GL=glass()
WA=mat('water',(.02,.16,.20),.02);
nt=WA.node_tree;n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=2.5;bu=nt.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.12;nt.links.new(n.outputs[0],bu.inputs['Height']);nt.links.new(bu.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal'])
def box(x0,x1,y0,y1,z0,z1,m,bev=.025,seg=3):
    bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2));o=bpy.context.object;o.scale=(x1-x0,y1-y0,z1-z0);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;b.limit_method='ANGLE'
    o.data.materials.append(m);return o
# plinth with pool cut
p=box(-7.4,7.6,-5.6,5.2,-.62,0,PL,0);c=box(-6.1,-.3,-4.5,-2.3,-.42,1,PL,0)
md=p.modifiers.new('c','BOOLEAN');md.object=c;md.operation='DIFFERENCE';md.solver='EXACT'
bv=p.modifiers.new('b','BEVEL');bv.width=.09;bv.segments=5;c.hide_render=True;c.hide_viewport=False
box(-6.1,-.3,-4.5,-2.3,-.41,-.10,WA,0)
# deck
for i in range(11): box(-6.1+.0,2.6,-2.14+i*.17,-2.14+i*.17+.155,.0,.07,WD,.008,1)
# ground floor
box(-5.2,3.0,-.3,4.2,0,.09,CON);box(-5.2,3.0,4.0,4.2,.09,3.0,W);box(-5.2,-5.0,-.3,4.2,.09,3.0,W);box(2.8,3.0,-.3,4.2,.09,3.0,W)
box(-5.0,2.8,3.9,3.99,.09,3.0,WD,0)
box(-5.75,3.2,-1.5,4.4,3.0,3.24,W,.03)
def glz(x0,x1,y,z0,z1,n):
    box(x0,x1,y,y+.02,z0,z1,GL,0)
    for i in range(n+1):
        x=x0+(x1-x0)*i/n;box(x-.03,x+.03,y-.05,y+.07,z0,z1,DK,.006,1)
    for z in(z0,z1):box(x0,x1,y-.05,y+.07,z-.03,z+.03,DK,.006,1)
glz(-4.97,2.77,-.15,.13,2.96,5)
# interior
box(-3.9,-1.2,2.2,3.1,.09,.5,SO,.08);box(-3.9,-1.2,2.9,3.2,.5,.95,SO,.08);box(-4.2,-.9,.7,2.9,.09,.11,RUG,0);box(-3.1,-2.0,1.1,1.7,.35,.42,WD);box(-2.65,-2.45,1.3,1.5,.1,.35,DK)
box(.6,2.3,1.6,2.5,.09,1.0,W);box(.5,2.4,1.5,2.6,1.0,1.06,CON)
# upper volume
X0,X1,Y0,Y1,Z0,Z1=-2.9,6.0,-2.0,3.8,3.24,6.35;t=.26
box(X0,X1,Y0,Y1,Z0,Z0+t,W);box(X0,X1,Y0,Y1,Z1-t,Z1,W);box(X0,X0+t,Y0,Y1,Z0+t,Z1-t,W);box(X1-t,X1,Y0,Y1,Z0+t,Z1-t,W);box(X0+t,X1-t,Y1-.2,Y1,Z0+t,Z1-t,W)
yg=Y0+.95;glz(.2,X1-t,yg,Z0+t,Z1-t,4)
n=23
for i in range(n):
    x=X0+t+.03+i*(.2-X0-t)/n;box(x,x+.085,yg-.14,yg+.02,Z0+t,Z1-t,WD,.006,1)
box(X0+t,.2,yg+.05,yg+.1,Z0+t,Z1-t,DK,0);box(.2,X1-t,Y1-.3,Y1-.21,Z0+t,Z1-t,WARM,0);box(.12,.2,yg,Y1-.2,Z0+t,Z1-t,WARM,0)
box(2.0,4.6,1.2,3.3,Z0+t,Z0+t+.45,SO,.1);box(1.9,4.7,3.3,3.45,Z0+t,Z0+t+1.2,WD)
# balcony glass

# right support wall + bench + steps
box(5.5,5.76,-1.2,3.8,0,3.24,CON);box(3.0,5.5,3.55,3.8,0,3.24,W)
for i in range(3): box(2.95,5.4,-5.0+i*1.02,-4.15+i*1.02,0,.05,CON,.02)
# lights inside
def area(x,y,z,sx,sy,e,c,rot=(0,0,0)):
    l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=e;l.color=c;o=bpy.data.objects.new('a',l);o.location=(x,y,z);o.rotation_euler=rot;S.collection.objects.link(o);return o
area(-1.1,1.9,2.95,6,2.5,150,(1,.66,.36));area(3,1.5,Z1-t-.05,4,2.5,120,(1,.68,.38));area(4.2,1,3.2,1.5,2,30,(1,.72,.45))
# palms
def palm(x,y,h,ln,seed):
    random.seed(seed);cu=bpy.data.curves.new('t','CURVE');cu.dimensions='3D';cu.bevel_depth=.12;cu.bevel_resolution=5;sp=cu.splines.new('BEZIER');sp.bezier_points.add(2)
    for i,(k,r) in enumerate([(0,1.35),(.5,.85),(1,.7)]):
        q=sp.bezier_points[i];q.co=(x+ln*k*k,y,h*k);q.handle_left_type=q.handle_right_type='AUTO';q.radius=r
    o=bpy.data.objects.new('t',cu);cu.materials.append(TR);S.collection.objects.link(o);top=Vector((x+ln,y,h));V=[];F=[]
    for f in range(26):
        a=f*2.39996+random.uniform(-.15,.15);el=1.15-1.75*(f/26)+random.uniform(-.08,.08);L=2.1+random.uniform(-.2,.25);d=Vector((math.cos(a),math.sin(a),0));s=Vector((-math.sin(a),math.cos(a),0));pos=top.copy();prev=None;N=46
        for i in range(N):
            k=i/N;ang=el-1.55*k**1.3;dirv=d*math.cos(ang)+Vector((0,0,math.sin(ang)));pos=pos+dirv*(L/N);up=dirv.cross(s).normalized()
            if up.z<0:up=-up
            w=.62*math.sin(math.pi*min(1,k*.9+.10))**.7
            if i>3:
                for sg in(-1,1):
                    tip=pos+(s*sg*.82+dirv*.55).normalized()*w-Vector((0,0,.16*w+.1*w*random.random()));b=len(V);hw=dirv*.018
                    mid=pos.lerp(tip,.5)+up*.03;V+= [pos-hw,pos+hw,mid+hw*1.1,mid-hw*1.1,tip];F+=[(b,b+1,b+2,b+3),(b+3,b+2,b+4)]
            r=.016*(1-k)+.004;b=len(V);V+=[pos-s*r,pos+s*r,pos+up*r*1.4]
            if prev is not None:
                for j in range(3):F.append((prev+j,prev+(j+1)%3,b+(j+1)%3,b+j))
            prev=b
    me=bpy.data.meshes.new('p');me.from_pydata(V,[],F);me.materials.append(GR);S.collection.objects.link(bpy.data.objects.new('p',me))
palm(-6.7,1.6,7.0,-.3,1);palm(6.9,4.3,8.0,.35,7)
# low hedge
me=[];V=[];F=[]
for i in range(5200):
    x=random.uniform(3.1,5.3);y=random.uniform(2.75,3.45);z=random.uniform(.05,.75);a=Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized()*.07;q=a.orthogonal().normalized()*.035;c=Vector((x,y,z));b=len(V);V+=[c-a,c+q,c+a,c-q];F.append((b,b+1,b+2,b+3))
m=bpy.data.meshes.new('h');m.from_pydata(V,[],F);m.materials.append(GR);S.collection.objects.link(bpy.data.objects.new('h',m))
# floor shadow catcher
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.60));fl=bpy.context.object;fl.is_shadow_catcher=True;fl.data.materials.append(PL)
# lighting
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.93,.96,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.5
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
k=area(-15,-13,17,4,4,7000,(1,.965,.92));aim(k,(0,0,1))
f=area(17,-10,9,10,10,450,(.9,.95,1));aim(f,(0,0,2))
cam=bpy.data.cameras.new('c');cam.lens=69;co=bpy.data.objects.new('c',cam);co.location=(13.5,-38,7.2);S.collection.objects.link(co);aim(co,(0,0,3.35));S.camera=co
S.render.engine='CYCLES';C=S.cycles;C.device='CPU';C.samples=SA;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.max_bounces=10;C.transparent_max_bounces=16
S.render.film_transparent=True;S.render.resolution_x=2160;S.render.resolution_y=1700;S.render.resolution_percentage=SC
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.45
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.filepath=OUT
bpy.ops.render.render(write_still=True)
