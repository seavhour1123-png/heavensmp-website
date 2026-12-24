"""My own flat colours for the blocks (no game textures)."""
import re
DYE=dict(white='e4e6e6',orange='e27a1c',magenta='b843ae',light_blue='43a9d8',yellow='efc02c',lime='74b524',pink='ea8fae',gray='4a4f54',light_gray='9a9a92',cyan='178a95',purple='7a2fae',blue='34419b',brown='76492a',green='566f20',red='a62c27',black='1a1b20')
B=[('lantern','ffb45a'),('sea_lantern','cfeee6'),
('grass_block','6da03f'),('coarse_dirt','775438'),('rooted_dirt','8a654a'),('dirt_path','a08a4e'),('podzol','6b4a22'),('packed_mud','8f6a50'),('mud_brick','8f6c50'),('mud','403c40'),('dirt','7d583c'),('farmland','5f3f26'),
('ochre_froglight','ffd98a'),('pearlescent_froglight','f0d0ea'),('verdant_froglight','d8f0c0'),('glowstone','ffc878'),('shroomlight','ff9c50'),('redstone_lamp','ffc070'),('end_rod','fff2dd'),('candle','ffc070'),('campfire','ff9040'),
('polished_deepslate','4a4a50'),('deepslate_tile','35353b'),('deepslate','48484e'),('polished_blackstone','34303a'),('blackstone','2b272f'),('dark_prismarine','2f5d50'),('prismarine','64a398'),
('quartz','ece6dc'),('calcite','dfe0da'),('smooth_sandstone','dccb98'),('cut_sandstone','d8c68f'),('chiseled_sandstone','d6c38c'),('sandstone','d7c58e'),('sand','dbcf9f'),
('raw_gold','dda132'),('gold_block','f3bf35'),('light_weighted','f3bf35'),('raw_','dda132'),
('oxidized_cut_copper','4e9c80'),('weathered_cut_copper','6a9a6c'),('cut_copper','c0694c'),('lightning_rod','c0694c'),
('mossy_stone','6d785c'),('mossy_cobble','66745a'),('stone_brick','7b7a7b'),('smooth_stone','a0a0a0'),('cobblestone','7f7f7f'),('stone','7e7e7e'),('polished_andesite','868a87'),('andesite','868684'),('diorite','bfc0c0'),('granite','996b57'),('tuff','6c6e66'),('gravel','83807e'),('clay','a0a6b2'),('basalt','55555a'),
('red_nether_brick','5a1512'),('nether_brick','33191e'),('resin_brick','cd5a20'),('purpur','a97ca9'),('brick','975a48'),
('stripped_dark_oak','60492f'),('dark_oak_lea','3f7a2c'),('dark_oak','45301a'),('stripped_spruce','75593a'),('spruce_lea','3f6641'),('spruce','6d5030'),('stripped_jungle','ab8455'),('jungle_lea','4b9a2c'),('jungle_planks','a17450'),('jungle','8a6440'),('stripped_mangrove','79383a'),('mangrove','74342f'),('stripped_oak','b19058'),('oak_lea','5a9838'),('oak_sap','5a9838'),('oak_planks','a5854f'),('oak','a08050'),('birch_lea','84a456'),('stripped_birch','c5b078'),('birch_log','d2cfc4'),('birch','c3b07a'),('cherry_lea','f0a9c6'),('stripped_cherry','d8928f'),('cherry_planks','e3b1ac'),('cherry','6a3a48'),('flowering_azalea','a886a0'),('azalea','6a8a38'),('warped','2c6b65'),('stripped_crimson','8c3a5b'),('crimson','6a3049'),('bamboo','c2a950'),
('moss','5c7331'),('wheat','d2b450'),('hay','c0a024'),('carrots','4f9a30'),('potatoes','4f9a40'),('beetroots','6f8a30'),('stem','6a9a3a'),('sweet_berry','3f7040'),('sugar_cane','8ab85a'),('fern','5f9a3f'),('short_grass','78ac48'),('lily_pad','3f8a30'),('cactus','5a8030'),('melon','7a9a28'),('pumpkin','d07c20'),('mushroom','c22a28'),
('azure','eef0e4'),('oxeye','f2f2ea'),('lily_of','f4f6f2'),('allium','b67ce8'),('poppy','e0322a'),('dandelion','ffd82e'),('cornflower','4c70e4'),('orchid','30b0f0'),
('bookshelf','8a6a40'),('barrel','86643a'),('chest','9a7030'),('decorated_pot','8f4d38'),('flower_pot','8a4a38'),('composter','7a5a30'),('note_block','6a4430'),('jukebox','6a4430'),('table','6a5038'),('loom','a08a68'),('lectern','a5854f'),('daylight','8a7a60'),('smoker','5a5248'),('anvil','46464a'),('cauldron','4a4a4e'),('iron','d6d6d6'),('chain','3c4250'),('emerald','30c45c'),('lapis','2850a0'),('diamond','6ae6de'),('redstone','b81c0a'),('honey','f0a030'),('cake','f0e8e0'),('cobweb','e8e8e8'),('bell','f0c040'),('ladder','8a6a40'),('brewing','6a6a6a'),('terracotta','98604a'),('glass','c8e4ee'),('water','2a6fa8'),('pressure','8a8a8a')]
NEW=dict(sea_lantern='c4ece8',bedrock='3c3c3f',blue_ice='7fb2f2',packed_ice='a8c8f2',snow_block='eef4f6',copper_block='c06c4e',cobbled_deepslate='4c4c51',slime_block='6fbe58',redstone_block='b01a0c',crying_obsidian='4a1c86',obsidian='1b1426',amethyst_block='8a63c6',bone_block='d9d3b8',weathered_copper='6b9a70',copper_grate='b8694c',waxed_oxidized_copper='4fa182',cobweb='dfe3e6',
chiseled_red_sandstone='b5601f',smooth_red_sandstone='b8631f',cut_red_sandstone='bc661f',red_sandstone='b55f20',gilded_blackstone='5a3d22',crimson_hyphae='6a1a22',crimson_stem='7a2436',crimson_nylium='8c2020',crimson_planks='6b3048',magma_block='d9541a',netherrack='652a2a',fire='ff8a26',soul_fire='38dcf2',soul_sand='4d3a2f',soul_soil='473629',tinted_glass='2c2533',end_stone_bricks='dadf9f',end_stone='dcdc9e',sculk='0c2f3a',reinforced_deepslate='5d625c',cherry_log='4a2a36',cherry_wood='4a2a36',netherite_block='46414a',mud_bricks='8a6a50',tuff_bricks='676b62',polished_tuff='62675f',chiseled_tuff='5a5f57',basalt='4c4b51',polished_basalt='5b5a60',polished_andesite='858987',deepslate_tiles='38383e')
LIT=dict(magma_block=.9,crying_obsidian=.28,fire=9,soul_fire=8,sculk=.12,sea_lantern=3.5,ochre_froglight=4,pearlescent_froglight=4,verdant_froglight=4,glowstone=4,shroomlight=4,lantern=7,soul_lantern=6,redstone_lamp=4,end_rod=6,candle=6,campfire=10)
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple(x/12.92 if x<.04045 else((x+.055)/1.055)**2.4 for x in c)
def col(n):
    if n in NEW:return lin(NEW[n])
    if n=='soul_lantern':return lin('70e0f0')
    if n.endswith('tulip'):
        for d in DYE:
            if n.replace('potted_','').startswith(d):return lin(DYE[d])
    m=re.match(r'(light_blue|light_gray|[a-z]+)_(concrete|wool|carpet|terracotta|stained|glazed|bed|wall_banner|banner|shulker)',n)
    if m and m[1] in DYE:
        h=lin(DYE[m[1]])
        if m[2]=='terracotta':h=tuple(.55*a+.45*b for a,b in zip(h,lin('98604a')))
        return h
    for k,h in B:
        if k in n:return lin(h)
    print('nocol',n);return lin('808080')
