"""V6.8.5. Loaded in the same editor context as author.py."""
head='/Game/Art/Character/PC/CH_P_EVE_Head/'
eye=head+'Materials/MI_EyeRefractive1'
# Keep the optics and animated mask, with a slightly cooler, rose-violet iris.
eyes=material_instance(eye,eye+'_Cin',{
    'IrisHueShift':.84,'IrisHueTint':(1.31,.439,1.025,1.),'IrisBrightness':7.72,
    'PupilScale':.835,'SecondaryEnvBalance':(.126,.126,.13,1.),
    'EyeGlowColor':(0.,0.,0.,1.),'SpecularityIris':0.,'SpecularityScelera':0.,'ShadowRadius':.23})
brow=material_instance(head+'Materials/MI_EyeBrow1',head+'Materials/testmaterial_eyebrow',{
    'BaseColour':(.0089,.00465,.0102,0.),'RefractionDepthBias':0.,'Mask':'T_Brow_O'},direct=True)
maps=[textures.pop('T_Brow_O')]
for suffix in 'AN':
    key='Tex_P_EVE_Head_'+suffix
    t=import_file(head+'Textures/'+key,work/'surfaces'/(key+'.tga'))
    c=u.TextureCompressionSettings
    setprops(t,compression_settings=c.TC_BC7 if suffix=='A' else c.TC_NORMALMAP,
             srgb=suffix=='A',mip_gen_settings=u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE,
             flip_green_channel=False,never_stream=True)
    save(t)
    maps.append(t)
label(8240,'EditorReferences',list(parents.values()))
label(8243,'Face',[eyes,brow]+maps)
(work/'instances.json').write_text(json.dumps(links,indent=2))
