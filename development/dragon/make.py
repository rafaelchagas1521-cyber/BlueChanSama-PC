"""Build, export and render the original D character."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import *
import head
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=.01
sc.render.engine='CYCLES'
sc.cycles.samples=8
sc.cycles.use_denoising=True
sc.cycles.max_bounces=4
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
b.context.preferences.filepaths.save_version=0
sc.world=b.data.worlds.new('Softbox')
sc.world.color=(.21,.216,.277)
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
def materialize():
    for name,meta in materials.items():
        m=b.data.materials.new(name)
        m.diffuse_color=(*meta['color'],1)
        m.use_nodes=True
        tree=m.node_tree
        p=tree.nodes.get('Principled BSDF')
        for k,val in [('Base Color',m.diffuse_color),('Roughness',meta['rough']),('Metallic',meta['metal']),('Emission Color',m.diffuse_color),('Emission Strength',meta['glow'])]:
            p.inputs[k].default_value=val
        if name=='Prism':
            coords=tree.nodes.new('ShaderNodeTexCoord')
            axes=tree.nodes.new('ShaderNodeSeparateXYZ')
            ramp=tree.nodes.new('ShaderNodeValToRGB')
            ramp.color_ramp.elements[0].color=(.018,.68,1,1)
            ramp.color_ramp.elements[1].color=(.003,.014,.41,1)
            ramp.color_ramp.elements.new(.32).color=(.013,.24,1,1)
            ramp.color_ramp.elements.new(.62).color=(.008,.032,.77,1)
            tree.links.new(coords.outputs['UV'],axes.inputs[0])
            tree.links.new(axes.outputs['Y'],ramp.inputs[0])
            tree.links.new(ramp.outputs[0],p.inputs['Base Color'])
            tree.links.new(ramp.outputs[0],p.inputs['Emission Color'])
        if name in ('Veil','Magenta'):
            tex=tree.nodes.new('ShaderNodeTexImage')
            tex.image=b.data.images.load(str(out/'surfaces'/('T_'+name+'_A.tga')),check_existing=True)
            if name=='Veil':
                tex.image.alpha_mode='CHANNEL_PACKED'
                tree.links.new(tex.outputs['Alpha'],p.inputs['Alpha'])
            tex.image.pack()
            tex.location=(-440,260)
            tree.links.new(tex.outputs[0],p.inputs[0])
        if meta['tex']:
            tex=tree.nodes.new('ShaderNodeTexImage')
            tex.image=b.data.images.load(str(root/'concepts'/meta['tex']),check_existing=True)
            tex.image.pack()
            tex.location=(-460,360)
            tree.links.new(tex.outputs[0],p.inputs[0])
        if name in ('Brocade','Onyx','Tulle','Lace','Satin','Scutes','Porcelain'):
            noise=tree.nodes.new('ShaderNodeTexNoise')
            noise.inputs['Scale'].default_value=460
            noise.location=(-630,-240)
            bump=tree.nodes.new('ShaderNodeBump')
            bump.inputs['Strength'].default_value=.2
            bump.inputs['Distance'].default_value=.05
            bump.location=(-260,-220)
            tree.links.new(noise.outputs[0],bump.inputs['Height'])
            tree.links.new(bump.outputs[0],p.inputs['Normal'])
def create():
    objs={}
    for name,(v,f,uv,ms,bindings) in D.items():
        me=b.data.meshes.new(name)
        me.from_pydata(v,[],f)
        me.update()
        ob=b.data.objects.new(name,me)
        sc.collection.objects.link(ob)
        layer=me.uv_layers.new()
        from array import array
        layer.data.foreach_set('uv',array('f',(a for pair in uv for a in pair)))
        mats=list(dict.fromkeys(ms))
        for m in mats:me.materials.append(b.data.materials[m])
        me.polygons.foreach_set('material_index',array('i',(mats.index(m) for m in ms)))
        me.polygons.foreach_set('use_smooth',[name!='Crystal']*len(f))
        assert not me.validate(verbose=True),name
        print(name,len(v),len(f),mats)
        objs[name]=ob
    return objs
def studio():
    for loc,power,color,size in [
        ((-116,-152,225),544000,(1,.81,.74),100),
        ((118,-90,146),245000,(.62,.73,1),110),
        ((-90,58,170),710000,(.64,.73,1),75),
        ((54,70,202),690000,(1,.57,.38),65)]:
        b.ops.object.light_add(type='AREA',location=loc)
        l=b.context.object
        l.data.energy=power
        l.data.color=color
        l.data.size=size
        l.rotation_euler=(V((0,0,124))-l.location).to_track_quat('-Z','Y').to_euler()
    b.ops.object.camera_add()
    cam=b.context.object
    sc.camera=cam
    cam.data.type='ORTHO'
    cam.data.clip_end=2500
    return cam
def shot(name,angle=0,portrait=False):
    cam=sc.camera
    h=162 if portrait else 92
    cam.location=(440*sin(angle),-440*cos(angle),h+(4 if portrait else 23))
    cam.rotation_euler=(V((0,0,h))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=44 if portrait else 195
    sc.render.resolution_x,sc.render.resolution_y=(640,720) if portrait else (720,1080)
    sc.render.filepath=str(out/(name+'.png'))
    b.ops.render.render(write_still=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    head.portrait()
    head.locks()
    if 'body' in args:
        import dress
        dress.create()
    materialize()
    objects=create()
    if 'body' in args:
        import anatomy
        anatomy.finish(objects)
    import portrait
    portrait.bake(objects['Visage'])
    studio()
    if 'portrait' in args:
        shot('face',0,True)
        shot('angle',.95,True)
        shot('profile',pi/2,True)
    if 'render' in args:
        shot('front')
        shot('three',.46)
        shot('back',3.07)
    b.ops.object.select_all(action='DESELECT')
    for area in b.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.overlay.show_overlays=False
            area.spaces.active.shading.color_type='TEXTURE'
    sc.camera.location=(135,-510,113)
    sc.camera.data.ortho_scale=193
    sc.camera.rotation_euler=(V((0,0,92))-sc.camera.location).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x,sc.render.resolution_y=840,1260
    sc.render.filepath='//D-preview.png'
    b.ops.wm.save_as_mainfile(filepath=str(out/'D-sculpt.blend'))

    if 'export' in args:
        import binding
        binding.run(objects)

    if 'pose' in args:
        import native
        native.generate(objects,sc)
        if 'lids' in args:
            sc.frame_set(1)
            geom=objects['Visage'].data
            keys=geom.shape_keys.key_blocks
            animated=[keys[k+'_'+s] for s in ('L','R') for k in ('upLid_down','loLid_up')]
            for k in animated:k.value=1
            shot('blink',0,True)
            for k in animated:k.value=0
