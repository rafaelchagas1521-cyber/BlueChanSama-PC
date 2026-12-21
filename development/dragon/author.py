"""Build a private mod workspace from only the original D geometry and references."""
from pathlib import Path
import unreal as u
import json
root=Path(__file__).resolve().parents[1]
native_face='NativeFace' in Path(u.Paths.project_dir()).resolve().parts
work=root/'build'/('face6' if native_face else 'dragon')
if native_face and 'Motion65' in Path(u.Paths.project_dir()).resolve().parts:
    work=root/'build/Motion65/face6'
noble='Noble67' in Path(u.Paths.project_dir()).resolve().parts
if noble:work=root/'build/Noble67'
a2='A268' in Path(u.Paths.project_dir()).resolve().parts
if a2:work=root/'build/A268'
locks='Flux688' in Path(u.Paths.project_dir()).resolve().parts
arc=locks or 'Flux687' in Path(u.Paths.project_dir()).resolve().parts
drape=arc or 'Flux686' in Path(u.Paths.project_dir()).resolve().parts
hip=drape or 'Flux685' in Path(u.Paths.project_dir()).resolve().parts
sides=hip or 'Flux684' in Path(u.Paths.project_dir()).resolve().parts
waist=sides or 'Flux683' in Path(u.Paths.project_dir()).resolve().parts
flux=waist or 'Flux682' in Path(u.Paths.project_dir()).resolve().parts
if flux:
    noble=True
    work=root/('build/Flux688' if locks else 'build/Flux687' if arc else 'build/Flux686' if drape else 'build/Flux685' if hip else 'build/Flux684' if sides else 'build/Flux683' if waist else 'build/Flux682')
outfit683='Outfit683' in Path(u.Paths.project_dir()).resolve().parts
outfit690='Outfit690' in Path(u.Paths.project_dir()).resolve().parts
outfit689=outfit690 or 'Outfit689' in Path(u.Paths.project_dir()).resolve().parts
outfit684=outfit689 or 'Outfit684' in Path(u.Paths.project_dir()).resolve().parts
if outfit683 or outfit684:work=root/('build/Outfit690' if outfit690 else 'build/Outfit689' if outfit689 else 'build/Outfit684' if outfit684 else 'build/Outfit683')
face685='Face685' in Path(u.Paths.project_dir()).resolve().parts
if face685:
    work=root/'build/Face685'
    native_face=True
spec=json.loads((work/'exports.json').read_text())
lib=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
ed=u.MaterialEditingLibrary
mp=u.MaterialProperty
dst='/Game/DragonD'
def load(path):
    if lib.does_asset_exist(path):return lib.load_asset(path)
def save(asset):
    if not lib.save_loaded_asset(asset,False):raise RuntimeError(asset.get_name())
def setprops(item,**props):
    for k,v in props.items():item.set_editor_property(k,v)
def asset(path,cls,factory):
    folder,name=path.rsplit('/',1)
    return load(path) or tools.create_asset(name,folder,cls,factory)
def import_file(path,file,options=None):
    folder,name=path.rsplit('/',1)
    task=u.AssetImportTask()
    setprops(task,automated=True,replace_existing=True,save=True,filename=str(file),destination_name=name,destination_path=folder)
    if options:task.set_editor_property('options',options)
    tools.import_asset_tasks([task])
    u.log('D_IMPORT '+str(task.get_editor_property('imported_object_paths')))
    result=load(path)
    if not result:raise RuntimeError(path)
    return result

# Use game-provided permutations through MI parent references. The proxy parents
# only exist in the editor and are isolated in 8240, which is never deployed.
parents={}
textures={}
links={}
def texture(key):
    if key in textures:return textures[key]
    source=work/'surfaces'/(key+'.tga')
    if key in ('T_Zero','T_Skin_M') and (noble or native_face):
        source=root/'build/dragon/surfaces'/(key+'.tga')
    t=import_file(dst+'/'+key,source)
    if key.endswith('Auricle_A') and key!='T_Auricle_A':
        setprops(t,compression_settings=u.TextureCompressionSettings.TC_BC7,srgb=True,
                 mip_gen_settings=u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE,never_stream=True)
    elif key.endswith('Auricle_N') and key!='T_Auricle_N':
        setprops(t,compression_settings=u.TextureCompressionSettings.TC_NORMALMAP,srgb=False,
                 flip_green_channel=False,never_stream=True)
    elif key.endswith('_N'):
        setprops(t,compression_settings=u.TextureCompressionSettings.TC_NORMALMAP,srgb=False)
    elif key=='T_Brow_O':
        # Preserve the original colour sampler and the native two-strip UVs.
        setprops(t,compression_settings=u.TextureCompressionSettings.TC_BC7,srgb=True,
                 mip_gen_settings=u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
    elif key.endswith('_M') or key=='T_Zero':
        setprops(t,compression_settings=u.TextureCompressionSettings.TC_MASKS,srgb=False)
    else:
        setprops(t,compression_settings=u.TextureCompressionSettings.TC_DEFAULT,srgb=True)
    save(t)
    textures[key]=t
    return t

def proxy(path,values):
    if path in parents:return parents[path]
    proxy=asset(path,u.Material,u.MaterialFactoryNew())
    ed.delete_all_material_expressions(proxy)
    setprops(proxy,used_with_skeletal_mesh=True,used_with_morph_targets=True)
    current=None
    for i,(name,value) in enumerate(values.items()):
        if isinstance(value,str):
            param=ed.create_material_expression(proxy,u.MaterialExpressionTextureSampleParameter2D,-1450,310*i)
            sample=u.MaterialSamplerType
            st=sample.SAMPLERTYPE_NORMAL if value.endswith('_N') else sample.SAMPLERTYPE_MASKS if value.endswith('_M') or value=='T_Zero' else sample.SAMPLERTYPE_COLOR
            setprops(param,parameter_name=name,texture=texture(value),sampler_type=st)
        elif isinstance(value,tuple):
            param=ed.create_material_expression(proxy,u.MaterialExpressionVectorParameter,-1450,310*i)
            setprops(param,parameter_name=name,default_value=u.LinearColor(1,1,1,1))
        else:
            param=ed.create_material_expression(proxy,u.MaterialExpressionScalarParameter,-1450,310*i)
            setprops(param,parameter_name=name,default_value=0.)
        if current:
            add=ed.create_material_expression(proxy,u.MaterialExpressionAdd,-1250+i*125,180*i)
            if not ed.connect_material_expressions(current,'',add,'A'):raise RuntimeError('A '+name)
            if not ed.connect_material_expressions(param,'',add,'B'):raise RuntimeError('B '+name)
            current=add
        else:current=param
    if not ed.connect_material_property(current,'',mp.MP_BASE_COLOR):raise RuntimeError('Unconnected '+path)
    ed.recompile_material(proxy)
    save(proxy)
    parents[path]=proxy
    return proxy

def make_material(name,data):
    pc='/Game/Art/Character/PC/'
    tint=(1.,1.,1.,1.)
    base='D_Portrait' if data['tex'] else 'T_'+name+'_A'
    normal='T_'+name+'_N'
    if not (work/'surfaces'/(normal+'.tga')).exists():normal='T_Flat_N'
    if name in ('Porcelain','Blush','Portrait','Auricle'):
        path=pc+'CH_P_EVE_09/Materials/MI_P_EVE_09_Skin'
        values={'BaseColor':base,'BaseNormal':normal,'BaseTint':tint,'ORSS Mask':'T_Skin_M',
                'NC_E Mask':'T_Zero','GlobalRoughness':.9,'NormalStrength':.65}
    elif name=='Veil':
        # This two-sided permutation uses angle-dependent opacity. It reads
        # the woven normal directly, without a cutout or a textured skin arm.
        assert normal=='T_Veil_N'
        path=pc+'CH_P_EVE_08/Materials/MI_EVE_Cos_08_Vinyl'
        values={'Baked NormalMap':normal,'GlassColor In':(.023,.018,.041,1.),
                'GlassColor Out':(.009,.006,.021,1.),'GlassColor Fresnel':1.17,
                'Opacity Inner':.518,'Opacity Out':.814,'Opacity Fresnel':1.85,
                'RoughnessMin':.527,'RoughnessMax':.731,'HDR_Intensity':.008,
                'Fresnel_Pow':1.43,'RefractionDepthBias':0.}
    elif name in ('Glacier','Iridescence'):
        path=pc+'CH_P_EVE_30/Materials/MI_CH_EVE_30_GlowEmissive'
        values={'Eye Core HDR Tint':tuple(c*3.1 for c in data['color'])+(1.,),
                'Boost':.5,'EmissiveBrightScale':float(data['glow'])*1.12,'Mult':1.15}
    else:
        path=pc+'CH_P_EVE_09/Materials/MI_CH_P_EVE_09_Suit'
        values={'Basecolor':base,'ORM':'T_'+name+'_M','Baked NormalMap':normal,'Mask':'T_Zero',
                'Pattern01_NormalIntensity':0.,'Pattern01_BasecolorIntensity':0.,'HDR_Intensity':.25}
    return material_instance(dst+'/MI_'+name,path,values)

def material_instance(target,path,values,direct=False):
    if (native_face or noble) and not direct and path in parents:
        ref=parents[path]
    elif (native_face or noble) and not direct:
        # Use the same import class that will be present at runtime.
        ref=asset(path,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
        stub=proxy('/Game/DLabels/M_'+target.rsplit('/',1)[1],values)
        ed.set_material_instance_parent(ref,stub)
        ed.update_material_instance(ref)
        save(ref)
        parents[path]=ref
    else:
        ref=proxy(path,values)
    mi=asset(target,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
    ed.set_material_instance_parent(mi,ref)
    ed.clear_all_material_instance_parameters(mi)
    for param,value in values.items():
        if isinstance(value,str):
            ed.set_material_instance_texture_parameter_value(mi,param,texture(value))
        elif isinstance(value,tuple):
            ed.set_material_instance_vector_parameter_value(mi,param,u.LinearColor(*value))
        else:
            ed.set_material_instance_scalar_parameter_value(mi,param,value)
    # UE 4.26 can return False on successful assignment. verify.py checks the cooked values.
    ed.update_material_instance(mi)
    save(mi)
    links[mi.get_name()]={'parent':path,'values':values}
    return mi

def ear_material(name):
    # Keep the stock skin permutation. Give only the pointed ear its own
    # colour and relief, referencing both masks from D's shared module.
    return material_instance(dst+'/MI_'+name,'/Game/Art/Character/PC/CH_P_EVE_09/Materials/MI_P_EVE_09_Skin',{
        'BaseColor':'T_'+name+'_A','BaseNormal':'T_'+name+'_N','BaseTint':(1.,1.,1.,1.),
        'ORSS Mask':'T_Skin_M','NC_E Mask':'T_Zero','GlobalRoughness':.9,'NormalStrength':.78})

def model(part):
    path=part['path']
    skpath=part['skeleton']
    sk=load(skpath)
    ui=u.FbxImportUI()
    setprops(ui,automated_import_should_detect_type=False,import_mesh=True,import_as_skeletal=True,
             import_materials=False,import_textures=False,import_animations=False,create_physics_asset=outfit684,
             mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH)
    if sk:ui.set_editor_property('skeleton',sk)
    options=ui.get_editor_property('skeletal_mesh_import_data')
    setprops(options,import_morph_targets='Face' in path)
    ob=import_file(path,work/(part['name']+'.fbx'),ui)
    if not isinstance(ob,u.SkeletalMesh):raise RuntimeError(path)
    skeleton=ob.get_editor_property('skeleton')
    if not skeleton:raise RuntimeError('Missing skeleton '+path)
    if skeleton.get_path_name().split('.')[0]!=skpath:
        save(skeleton)
        if not lib.rename_loaded_asset(skeleton,skpath):raise RuntimeError('Skeleton '+skpath)
    save(skeleton)
    if outfit684:
        # Only retain a reference. Editor-generated stand-ins belong to
        # the excluded chunk, never to the two shipped costume meshes.
        physics=ob.get_editor_property('physics_asset')
        if not physics:raise RuntimeError('Physics stand-in unavailable: '+path)
        dest=path+('_Physics' if part['name']=='CH_P_EVE_09' else '_PhysicsAsset')
        save(physics)
        if physics.get_path_name().split('.')[0]!=dest:
            if not lib.rename_loaded_asset(physics,dest):raise RuntimeError(dest)
        assert physics.get_path_name().split('.')[0]==dest
        parents[dest]=physics
        save(physics)
        u.log('D_BODY_PHYSICS '+dest)
    slots=list(ob.get_editor_property('materials'))
    names=[]
    for index,slot in enumerate(slots):
        name=str(slot.get_editor_property('material_slot_name')).split('.')[0]
        names.append(name)
        slot.set_editor_property('material_interface',mats[name])
        slots[index]=slot
    if set(names)!=set(part['triangles']):
        raise RuntimeError('FBX slot mismatch on '+path+' '+str(names)+' expected '+str(list(part['triangles'])))
    setprops(ob,materials=slots)
    for slot in ob.get_editor_property('materials'):
        if not slot.get_editor_property('material_interface'):raise RuntimeError('Unbound '+path)
    save(ob)
    u.log('D_MESH '+path+' '+str(names))
    return ob
def label(chunk,name,assets):
    f=u.DataAssetFactory()
    setprops(f,data_asset_class=u.PrimaryAssetLabel)
    item=asset('/Game/DLabels/PAL_'+name,u.PrimaryAssetLabel,f)
    rules=u.PrimaryAssetRules()
    setprops(rules,priority=10,chunk_id=chunk,apply_recursively=False,cook_rule=u.PrimaryAssetCookRule.ALWAYS_COOK)
    setprops(item,rules=rules,explicit_assets=assets,label_assets_in_my_directory=False)
    save(item)
    u.log('D_LABEL '+str(chunk)+' '+str(len(assets)))
if face685:
    exec((root/'dragon/face685_author.py').read_text(encoding='utf-8'))
elif outfit683 or outfit684:
    assert len(spec['parts'])==2 and spec['fit']==('690' if outfit690 else '689' if outfit689 else '684' if outfit684 else '683')
    dummy=proxy('/Game/DLabels/M_LocalOnly',{'preview':.1})
    mats={}
    for name in sorted({m for part in spec['parts'] for m in part['triangles']}):
        mi=asset(dst+'/MI_'+name,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
        ed.set_material_instance_parent(mi,dummy)
        ed.update_material_instance(mi)
        save(mi)
        mats[name]=mi
    objects=[model(part) for part in spec['parts']]
    label(8240,'EditorReferences',list(parents.values())+list(mats.values()))
    label(8242,'Outfit',objects)
elif noble or a2:
    # Existing materials stay in 01 and 04. A dedicated ear material,
    # when requested, belongs only to this salon slot.
    part,=spec['parts']
    assert (part['name'],part['bones'])==(('EVE_HR_Nier_03',144) if a2 else ('EVE_HR_Nikke_02',144 if flux else 225))
    dummy=proxy('/Game/DLabels/M_LocalOnly',{'preview':.1})
    mats={}
    detailed=noble and spec.get('ear_version')=='NobleAuricle'
    for name in sorted(part['triangles']):
        if detailed and name=='Auricle':continue
        if flux and (name.startswith('DLayer') or name=='DFringe'):continue
        mi=asset(dst+'/MI_'+name,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
        ed.set_material_instance_parent(mi,dummy)
        ed.update_material_instance(mi)
        save(mi)
        mats[name]=mi
    shared_proxies=list(mats.values())
    extra=[]
    if detailed:
        mats['Auricle']=ear_material('NobleAuricle')
        shared_proxies.extend(textures.pop(k) for k in ('T_Skin_M','T_Zero'))
        extra=[mats['Auricle']]+list(textures.values())
    if flux:
        # These four local instances inherit the installed A2 maps, sampler
        # and static permutation. The salon slot and the DLC stay independent.
        original=part['skeleton'].rsplit('/',1)[0]
        parent=original+'/Materials/MI_CH_EVE_HR_A2'
        for name,gain in [('DLayer0',1.16),('DLayer1',.94),('DLayer2',.78),('DFringe',.98)]:
            def tint(r,g,b):
                return (r*gain,g*gain,b*gain,1.)
            # The installed fibre shader also has a dyed branch. Leaving its
            # white-hair scatter and dye roughness on washes D's locks out.
            params={
                'RootColor':tint(.032,.021,.074),'TipColor':tint(.062,.044,.134),
                'DyeColor':tint(.061,.039,.141),'Brightness':.405}
            if waist:
                gain={'DLayer0':1.07,'DLayer1':.99,'DLayer2':.91,'DFringe':1.}[name]
                params.update(RootColor=tint(.012,.0085,.024),TipColor=tint(.024,.017,.049),
                              DyeColor=tint(.018,.012,.036),Brightness=.235,Scatter=.094,
                              DyeScatter=.094,Specular=.395,Roughness=.45,DyeRoughness=.45,
                              RandomValueVariation=.24,MipBias=-.72)
            if hip:
                # One dye and one fibre response, including the closed buns.
                gain=1.
                params.update(RootColor=tint(.013,.009,.025),TipColor=tint(.020,.014,.039),
                              DyeColor=tint(.017,.0115,.033),RandomValueVariation=.14,
                              Specular=.366,Roughness=.46,DyeRoughness=.46)
            mats[name]=material_instance(dst+'/MI_'+name,parent,params)
            extra.append(mats[name])
    hair=model(part)
    if flux:
        sk=hair.get_editor_property('skeleton')
        factory=u.AnimBlueprintFactory()
        setprops(factory,target_skeleton=sk)
        driver=asset(original+'/EVE_HR_Nier_03_AnimBP',u.AnimBlueprint,factory)
        save(driver)
        shared_proxies.extend([driver,sk])
        options=(waist,True,True,True,True) if arc else (waist,True,True,True) if drape else (waist,True,True) if hip else (waist, True) if sides else (waist,)
        if not u.DragonClothLibrary.bind_layers(hair,u.load_class(None,driver.get_path_name()+'_C'),*options):
            raise RuntimeError('Unable to bind all three D layers')
        save(hair)
    label(8240,'EditorReferences',list(parents.values())+shared_proxies)
    label(8246 if a2 else 8245,'A2' if a2 else 'Noble',[hair]+extra)
elif native_face:
    # Reuse the V5 shared chunk byte-for-byte. Only the slot paths are
    # needed by the importer. Place all editor stand-ins in the excluded 8240.
    dummy=proxy('/Game/DLabels/M_LocalOnly',{'preview':.1})
    mats={}
    detailed=work==root/'build/Motion65/face6'
    for name in sorted({m for part in spec['parts'] for m in part['triangles']}):
        if detailed and name=='Auricle':continue
        if name in ('Ink','IrisSilk'):continue
        mi=asset(dst+'/MI_'+name,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
        ed.set_material_instance_parent(mi,dummy)
        ed.update_material_instance(mi)
        save(mi)
        mats[name]=mi
    shared_proxies=list(mats.values())
    ear_assets=[]
    if detailed:
        mats['Auricle']=ear_material('BaseAuricle')
        ear_assets=[mats['Auricle']]
        shared_proxies.extend(textures.pop(k) for k in ('T_Skin_M','T_Zero'))
    pc='/Game/Art/Character/PC/'
    # Inherit the game's compiled two-sided MSM_Hair permutation. Keep
    # mask and packed strand data local to the D hair chunk.
    hr=pc+'00_HR/EVE_HR_01/Materials/MI_EVE_HR_01_'
    def fibres(name,root,tip,roughness):
        return material_instance(dst+'/MI_'+name,hr+'TypeA',{
            'Alpha':'T_Coverage_M','HairTexture':'T_Fibre_M',
            'RootColor':root,'TipColor':tip,'Brightness':.405,
            'Roughness':roughness,'Specular':.395,'Scatter':.094,
            'PixelDepthOffset':.014,'MipBias':-1.25,'TipPower':1.12,
            'Tangent':(0.,2.,0.,1.)})
    mats['Ink']=fibres('Ink',(.028,.019,.062,1.),(.054,.042,.129,1.),.46)
    mats['IrisSilk']=fibres('IrisSilk',(.045,.031,.092,1.),(.084,.065,.193,1.),.421)
    # Clear only the auxiliary Type A ponytail. Its physics, alternate
    # styles, head material and the gameplay weapon are left in the game.
    tail=material_instance(hr+'Tail_TypeA',hr+'TypeA',{
        'Alpha':'T_ClearTail_M','HairTexture':'T_ClearTail_M','PixelDepthOffset':0.})
    eye=pc+'CH_P_EVE_Head/Materials/MI_EyeRefractive1'
    # Both stock instances use the same iris, normals, optics and pupil.
    # The sibling has its own precompiled eye shader, so no parent cycle.
    eyes=material_instance(eye,eye+'_Cin',{
        'IrisHueShift':.84,'IrisHueTint':(1.31,.368,.965,1.),'IrisBrightness':7.63,
        'PupilScale':.817,
        'SecondaryEnvBalance':(.126,.126,.13,1.),'EyeGlowColor':(0.,0.,0.,1.),
        'SpecularityIris':0.,'SpecularityScelera':0.,'ShadowRadius':.23})
    head=pc+'CH_P_EVE_Head/'
    brow=material_instance(head+'Materials/MI_EyeBrow1',head+'Materials/testmaterial_eyebrow',{
        'BaseColour':(.0089,.00465,.0102,0.),'RefractionDepthBias':0.,
        'Mask':'T_Brow_O'},direct=True)
    # Keep the two native head materials, their shader permutations and
    # all expression controls. The skin samples both maps through UV0.
    face_maps=[textures.pop('T_Brow_O')]
    for suffix in ('A','N'):
        key='Tex_P_EVE_Head_'+suffix
        t=import_file(head+'Textures/'+key,work/'surfaces'/(key+'.tga'))
        c=u.TextureCompressionSettings
        setprops(t,compression_settings=c.TC_BC7 if suffix=='A' else c.TC_NORMALMAP,
                 srgb=suffix=='A',mip_gen_settings=u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE,
                 flip_green_channel=False)
        save(t)
        face_maps.append(t)
    objects=[model(part) for part in spec['parts']]
    assert len(objects)==3
    label(8240,'EditorReferences',list(parents.values())+shared_proxies)
    label(8242,'Outfit',objects[:2])
    label(8243,'Face',[eyes,brow]+face_maps)
    label(8244,'Hair',objects[2:]+ear_assets+[mats['Ink'],mats['IrisSilk'],tail]+list(textures.values()))
    (work/'instances.json').write_text(json.dumps(links,indent=2))
else:
    tex=import_file(dst+'/D_Portrait',work/'D_Portrait.png')
    textures['D_Portrait']=tex
    mats={k:make_material(k,v) for k,v in spec['materials'].items()}
    objects=[model(part) for part in spec['parts']]
    label(8240,'EditorReferences',list(parents.values()))
    label(8241,'Shared',list(mats.values())+list(textures.values()))
    (work/'instances.json').write_text(json.dumps(links,indent=2))
    label(8242,'Outfit',objects[:2])
    label(8243,'Face',objects[2:4])
    label(8244,'Hair',objects[4:])
u.log('D_ASSETS_OK')
