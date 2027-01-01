import klayout.db as db, klayout.lay as lay
lv=lay.LayoutView();lv.load_layout('g/jump_14_8_b.gds');lv.max_hier()
lv.set_config('background-color','#2a1fa8');lv.set_config('grid-visible','false');lv.set_config('text-visible','false')
lv.clear_layers()
for l,c,w in((67,'#6a60e0',1),(68,'#a9a2ff',1),(69,'#ff6db8',1),(70,'#7fe6ff',1),(71,'#ffffff',1)):
    p=lay.LayerProperties();p.source=f'{l}/20@1';p.fill_color=p.frame_color=int('0xff'+c[1:],16);p.dither_pattern=0 if l<71 else 5;p.width=w;p.transparent=False;lv.insert_layer(lv.end_layers(),p)
lv.zoom_box(db.DBox(2,3,94.6,104.3))
lv.save_image('hero.png',1300,1422)
