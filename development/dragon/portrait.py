"""Bake the 3D facial material onto a continuous UV island for the game."""
from geometry import *
from ocular import aperture

def bake(ob):
    source=ob.data
    original=source.uv_layers.active
    faces=[p for p in source.polygons if source.materials[p.material_index].name==face and len(p.vertices)==4 and p.vertices[0]<143*152]
    assert faces
    # Only the front facial surface uses this island. Keep eyelids, ears and hair separate.
    ids=sorted({v for poly in faces for v in poly.vertices})
    idx={i:k for k,i in enumerate(ids)}
    mesh=b.data.meshes.new('Portrait surface')
    mesh.from_pydata([source.vertices[i].co[:] for i in ids],[],[[idx[i] for i in p.vertices] for p in faces])
    mesh.update()
    obj=b.data.objects.new('Face material bake',mesh)
    b.context.scene.collection.objects.link(obj)
    coverage=mesh.attributes.new(name='Coverage',type='FLOAT',domain='POINT')
    base=mesh.color_attributes.new(name='Undertone',type='FLOAT_COLOR',domain='POINT')
    for i,old in enumerate(ids):
        x,y,z=source.vertices[old].co
        angle=abs((old%152+76)%152-76)
        fade=smooth((36-angle)/11.0)*smooth((166.1-z)/1.38)*smooth((z-151.65)/1.39)
        temple=smooth((z-159.4)/1.8)*smooth((165.8-z)/1.3)
        fade*=1-temple*smooth((angle-21.5)/6.5)
        # The original planar image contains painted scales. Hand this region
        # over to the enamel geometry, particularly on near-profile views.
        fade*=1-smooth((abs(x)-3.75)/.96)*smooth((160.98-z)/.55)*smooth((z-155.6)/1.42)
        fade*=1-smooth((angle-20)/8)*smooth((161.36-z)/1.52)
        # Avoid painting the reference fringe onto the animated forehead.
        # Give the lids a clean plum wash that can stretch during a blink.
        t=clamp((abs(x)-1.816)/3.898)
        ridge=aperture(t)[1]
        fade*=1-smooth((z-ridge+.42)/.50)
        shade=bell(abs(x)-4.17,2.134)*bell(z-ridge,.744)
        base.data[i].color=tuple(c*(1-k*shade) for c,k in zip(materials[skin]['color'],(.867,.887,.661)))+(1.,)
        coverage.data[i].value=fade
    mesh.uv_layers.new(name='Projection')
    mesh.uv_layers.new(name='Baked')
    projection,atlas=mesh.uv_layers['Projection'],mesh.uv_layers['Baked']
    for old,new in zip(faces,mesh.polygons):
        for a,c in zip(old.loop_indices,new.loop_indices):
            vi=source.loops[a].vertex_index
            z=source.vertices[vi].co.z
            projection.data[c].uv=original.data[a].uv
            target=(.5+((vi%152+76)%152-76)/82,.04+.92*(z-151.6)/17.75)
            atlas.data[c].uv=target
            original.data[a].uv=target
    mesh.uv_layers.active=atlas
    atlas.active_render=True
    material=b.data.materials.new('Projected porcelain')
    material.use_nodes=True
    mesh.materials.append(material)
    tree=material.node_tree
    tree.nodes.clear()
    node=tree.nodes.new
    link=tree.links.new
    uv=node('ShaderNodeUVMap')
    uv.uv_map='Projection'
    projected=node('ShaderNodeTexImage')
    target_node=next(n for n in b.data.materials[face].node_tree.nodes if n.type=='TEX_IMAGE')
    projected.image=target_node.image
    link(uv.outputs[0],projected.inputs[0])
    mask=node('ShaderNodeAttribute')
    mask.attribute_name='Coverage'
    mix=node('ShaderNodeMixRGB')
    wash=node('ShaderNodeAttribute')
    wash.attribute_name='Undertone'
    link(wash.outputs['Color'],mix.inputs[1])
    link(mask.outputs['Fac'],mix.inputs[0])
    link(projected.outputs[0],mix.inputs[2])
    emit=node('ShaderNodeEmission')
    link(mix.outputs[0],emit.inputs[0])
    link(emit.outputs[0],node('ShaderNodeOutputMaterial').inputs['Surface'])
    result=b.data.images.new('D portrait UV',width=1024,height=1024,alpha=False)
    dest=node('ShaderNodeTexImage')
    dest.image=result
    tree.nodes.active=dest
    b.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    b.context.view_layer.objects.active=obj
    scene=b.context.scene
    samples=scene.cycles.samples
    scene.cycles.samples=2
    if 'FINISHED' not in b.ops.object.bake(type='EMIT',margin=26,use_clear=True):raise RuntimeError('Bake failed')
    scene.cycles.samples=samples
    result.filepath_raw=str(out/'D_Portrait.png')
    result.file_format='PNG'
    result.save()
    result.pack()
    target_node.image=result
    b.data.objects.remove(obj,do_unlink=True)
    b.data.meshes.remove(mesh)
    b.data.materials.remove(material)
    print('Portrait UV bake complete',len(faces),'quads')
