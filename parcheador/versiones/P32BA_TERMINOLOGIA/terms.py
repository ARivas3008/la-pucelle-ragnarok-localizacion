"""Canonical project terms anchored to Japanese source; no game text corpus."""
# Canonical terms are complete names in the project. Distinct entities stay
# distinct: e.g. 聖母会 vs 聖女会; 闇の王子 vs 黒騎士; 魔界ゲート vs 不浄点.
# Alias pairs are case-sensitive; source anchor is required in the same event.
TERMS=[
 ('rosenqueen',r'ローゼンク[イィ]ーン','Compañía Rosenqueen',[
 ('Compañía Rosen Queen','Compañía Rosenqueen'),('compañía Rosen Queen','Compañía Rosenqueen'),('compañía Rosenqueen','Compañía Rosenqueen'),('Comercio Rosenqueen','Compañía Rosenqueen'),('Rosen Queen','Rosenqueen'),('Rosen-Queen','Rosenqueen'),('RosenQueen','Rosenqueen'),('sucursal de Rosenqueen','sucursal de la Compañía Rosenqueen')]),
 ('udon',r'うどん屋|やませみ','Udon Yamasemi',[
 ('al restaurante de udon Yamasemi','a Udon Yamasemi'),('al restaurante de udon、 Yamasemi','a Udon Yamasemi'),('del restaurante de udon Yamasemi','de Udon Yamasemi'),('el restaurante de udon Yamasemi','Udon Yamasemi'),('Yamasemi、 el restaurante de udon','Udon Yamasemi'),('Yamasemi, el restaurante de udon','Udon Yamasemi'),('Restaurante de udon Yamasemi','Udon Yamasemi'),('restaurante de udon Yamasemi','Udon Yamasemi'),('Tienda de udon Yamasemi','Udon Yamasemi')]),
 ('cathedral',r'聖女会大聖堂|聖女会大せい堂|大聖堂','Catedral de la Orden',[
 ('Catedral de la Santa Doncella','Catedral de la Orden'),('Catedral de la Santa Doncell','Catedral de la Orden'),('catedral de la Santa Doncella','Catedral de la Orden'),('Catedral de la Doncella','Catedral de la Orden')]),
 ('order',r'聖女会','Orden de la Doncella',[
 ('Vaya。 ¿Es usted una hermana de la Santa Doncella?','¿Es usted hermana de la Orden de la Doncella?'),('Iglesia de la Santa Doncella','Orden de la Doncella'),('iglesia de la Santa Doncella','Orden de la Doncella'),('Orden de la Santa Doncella','Orden de la Doncella'),('Iglesia de la Doncella','Orden de la Doncella'),('Congregación de la Santa Doncella','Orden de la Doncella'),('hermana de la Santa Doncella','hermana de la Orden de la Doncella'),('exorcista de la Santa Doncella','exorcista de la Orden de la Doncella'),('exorcistas de la Santa Doncella','exorcistas de la Orden de la Doncella')]),
 ('saint_light',r'光の聖女','Santa de la Luz',[
 ('Doncella de la Luz','Santa de la Luz'),('doncella de la luz','Santa de la Luz'),('Santa Doncella de la Luz','Santa de la Luz'),('santa de la luz','Santa de la Luz')]),
 ('saint_dark',r'闇の聖女','Santa de la Oscuridad',[
 ('Doncella de las Tinieblas','Santa de la Oscuridad'),('Doncella de la Oscuridad','Santa de la Oscuridad'),('Santa Oscura','Santa de la Oscuridad'),('Santa de las Tinieblas','Santa de la Oscuridad')]),
 ('deity',r'ポワト[ゥウー]?リ[ー]?ヌ|ポワトリーヌ|ポワトゥリーヌ|ポワトリヌ|ポワトゥリヌ','Poitreene',[
 ('Me lo ha dicho la diosa Poitrine hace un momento。','La diosa Poitreene me lo acaba de decir。'),('Poitrine','Poitreene'),('Poitrene','Poitreene')]),
 ('dark_world',r'魔界','Mundo Oscuro',[
 ('Mundo Demoníaco','Mundo Oscuro'),('mundo demoníaco','Mundo Oscuro'),('mundo de los demonios','Mundo Oscuro'),('Mundo de los Demonios','Mundo Oscuro'),('mundo oscuro','Mundo Oscuro')]),
 ('eringa',r'エリンギャ[ーァ]','Eringa',[
 ('Eringyas','Eringas'),('Eringya','Eringa'),('Eringyás','Eringas'),('Eringyá','Eringa')]),
 ('potaufeu',r'ポトフ','Pot-au-Feu',[
 ('Pot-au-feu','Pot-au-Feu'),('Pot au Feu','Pot-au-Feu'),('Pot au feu','Pot-au-Feu'),('Pot-Au-Feu','Pot-au-Feu'),('Pot-au-FEu','Pot-au-Feu')]),
 ('tarte',r'タルト山','Monte Tarte',[
 ('Monte Tarta','Monte Tarte'),('monte Tarta','Monte Tarte'),('monte Tarte','Monte Tarte'),('Monte Tart','Monte Tarte')]),
 ('chou_fleur',r'シュー[・]?フルール','Colina Chou-Fleur',[
 ('Colina Choux Fleurs','Colina Chou-Fleur'),('Colina Chou Fleur','Colina Chou-Fleur'),('colina Chou-Fleur','Colina Chou-Fleur'),('colina Choux Fleurs','Colina Chou-Fleur')]),
 ('crockett',r'クロケット','Crockett',[
 ('Aldea Croqueta','Aldea Crockett'),('aldea Croqueta','Aldea Crockett'),('Bosque Croqueta','Bosque Crockett'),('bosque Croqueta','Bosque Crockett')]),
 ('demon_stomach',r'悪魔の胃袋','Estómago del Diablo',[
 ('Panza del Diablo','Estómago del Diablo'),('panza del Diablo','Estómago del Diablo'),('Estómago del Demonio','Estómago del Diablo')]),
 ('training_cave',r'練武の洞窟','Cueva de entrenamiento',[
 ('Cueva de los Retos','Cueva de entrenamiento'),('Cueva de Entrenamiento','Cueva de entrenamiento')]),
 ('black_knight',r'黒騎士','Caballero Negro',[
 ('Caballero Oscuro','Caballero Negro'),('caballero oscuro','Caballero Negro')]),
 ('prier_title',r'魔王プリエ','Prier, Señora Demonio',[
 ('Prier、 Soberana de los Demonios','Prier、 Señora Demonio'),('Prier, Soberana de los Demonios','Prier, Señora Demonio'),('Prier、 Reina Demonio','Prier、 Señora Demonio')]),
]
# Exact source slots in the Japanese table. This prevents collisions of
# different source records caused by using the same Spanish text.
CHAR={
 14:('黒騎士','Caballero Negro'),148:('サラド神父の部屋','Cuarto de Salade'),
 150:('聖女会大聖堂内','Catedral de la Orden'),
 151:('聖女会大聖堂前','Atrio de la catedral'),
}
MAP={
 57:('聖女会大聖堂','Catedral de la Orden'),
 110:('聖女会礼拝堂','Capilla de la Orden'),
 111:('聖女会礼拝堂','Capilla de la Orden'),
 112:('落崩の回廊','Pasillo del Derrumbe'),
 115:('魔界','Mundo Oscuro'),
}
KIS={
 1:('にぎりこぶし','Puño cerrado'),
 60:('ウインドロッド','Vara del viento'),
 51:('大賢者の杖','Vara del gran sabio'),
}
# Each EBOOT field is verified against the original decrypted JP ELF.
ELF={
 (709278,23):('聖女会大聖堂前へ','Atrio de la catedral'),
 (764718,30):('タルト山','Monte Tarte'),
 (765118,30):('シュー・フルールの丘','Colina Chou-Fleur'),
 (765318,30):('練武の洞窟','Cueva de entrenamiento'),
 (765558,30):('クロケット村','Aldea Crockett'),
 (764798,30):('ムニエールの森','Bosque Meuniere'), # native font lacks verified grave e
}
