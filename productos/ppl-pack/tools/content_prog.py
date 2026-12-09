# -*- coding: utf-8 -*-
# Program data. Day rows: (ex_id, sets, reps, rir, rest, sets_label or None)
DAYS = [("PA",("Push A","Push A"),"Mon","Lun"),("PLA",("Pull A","Pull A"),"Tue","Mar"),("LA",("Legs A","Legs A"),"Wed","Mié"),
        ("PB",("Push B","Push B"),"Thu","Jue"),("PLB",("Pull B","Pull B"),"Fri","Vie"),("LB",("Legs B","Legs B"),"Sat","Sáb")]
DAY_FOCUS = {
 "PA":("Chest, shoulders, triceps - heavier emphasis","Pecho, hombros y tríceps - énfasis en carga"),
 "PLA":("Back, biceps, rear delts - vertical pull emphasis","Espalda, bíceps y deltoide posterior - énfasis en tracción vertical"),
 "LA":("Quads, hamstrings, calves - squat emphasis","Cuádriceps, isquios y gemelos - énfasis en sentadilla"),
 "PB":("Shoulders, chest, triceps - overhead emphasis","Hombros, pecho y tríceps - énfasis en press por encima de la cabeza"),
 "PLB":("Back thickness, rear delts, biceps - rowing emphasis","Espalda, deltoide posterior y bíceps - énfasis en remos"),
 "LB":("Glutes, quads, hamstrings, calves - hip emphasis","Glúteos, cuádriceps, isquios y gemelos - énfasis en cadera"),
}

FULL = ("Full sets as listed","Series completas según la tabla")
FS = ("Full sets","Series completas")
FSX = ("Full sets, +1 set on isolation work","Series completas, +1 serie en aislamiento")
DL = ("Cut sets by one third (minimum 2), weights -10%","Reduce un tercio las series (mínimo 2), pesos -10%")
BUILD = ("Build","Construir")
DELOAD = ("Deload","Descarga")
DELOADR = ("Deload + review","Descarga + revisión")

LEVELS = {
'beginner': dict(
  name=("Beginner","Principiante"),
  who=("Under 6 months of consistent lifting, or returning after a long break. You want to learn solid technique and build a base.",
       "Menos de 6 meses entrenando con constancia, o vuelves tras una pausa larga. Quieres aprender buena técnica y crear una base."),
  stats=[("5-6","exercises per session","ejercicios por sesión"),("45-60","minutes per session","minutos por sesión"),("2-3","sets per exercise","series por ejercicio")],
  deloads=[6,12],
  days={
   'PA':[('db_bench',3,'8-12','3 to 2','2 min',None),('ohp_db',3,'8-12','3 to 2','2 min',None),('cable_fly',2,'12-15','2','75 s',None),('lat_raise',3,'12-20','2','60 s',None),('pushdown',3,'10-15','2','60 s',None)],
   'PLA':[('lat_pd',3,'8-12','3 to 2','2 min',None),('cable_row',3,'8-12','3 to 2','2 min',None),('face_pull',3,'12-20','2','60 s',None),('ez_curl',3,'8-12','2','75 s',None),('hammer',2,'10-15','2','60 s',None)],
   'LA':[('leg_press',3,'10-15','3 to 2','2 min',None),('rdl',3,'8-12','3 to 2','2 min',None),('leg_ext',3,'12-15','2','75 s',None),('leg_curl',3,'10-15','2','75 s',None),('calf_stand',3,'12-15','2','60 s',None),('cable_crunch',2,'12-15','2','60 s',None)],
   'PB':[('db_incline',3,'8-12','3 to 2','2 min',None),('machine_shoulder',3,'10-12','3 to 2','2 min',None),('pushup',2,'8-15','3 to 2','90 s',None),('lat_raise',3,'15-20','2','60 s',None),('oh_ext',3,'10-15','2','60 s',None)],
   'PLB':[('pullup',3,'6-10','3 to 2','2 min',None),('db_row',3,'8-12','3 to 2','90 s',None),('rear_fly',3,'12-20','2','60 s',None),('inc_curl',3,'10-15','2','75 s',None),('hammer',2,'10-15','2','60 s',None)],
   'LB':[('goblet',3,'8-12','3 to 2','2 min',None),('hip_thrust',3,'8-12','3 to 2','2 min',None),('split_squat',2,'10-12','2','90 s',None),('seated_curl',3,'10-15','2','75 s',None),('calf_seated',3,'12-20','2','60 s',None),('plank',2,'30-45 s','2','60 s',None)],
  },
  weeks=[
   (1,("Learn","Aprender"),("2 sets per exercise (skip the 3rd set)","2 series por ejercicio (omite la 3.ª)"),"4",("Learn every movement. Light weights, perfect form, stop well before it gets hard.","Aprende cada movimiento. Pesos ligeros, técnica perfecta y para mucho antes de que cueste.")),
   (2,BUILD,FULL,"3",("Find the weight that lands you inside the rep range.","Encuentra el peso con el que te quedas dentro del rango de repeticiones.")),
   (3,BUILD,FS,"3",("Add reps first. Add weight once you reach the top of the range.","Primero suma repeticiones. Sube peso al llegar al tope del rango.")),
   (4,BUILD,FS,"2-3",("Add weight where you reached the top of the range.","Sube peso donde llegaste al tope del rango.")),
   (5,BUILD,FS,"2",("Best week of block 1. Technique stays clean.","Mejor semana del bloque 1. La técnica sigue limpia.")),
   (6,DELOAD,("2 sets per exercise, weights -10%","2 series por ejercicio, pesos -10%"),"4",("Easy week. Recover, sleep, eat well.","Semana fácil. Recupera, duerme y come bien.")),
   (7,("Reset","Reinicio"),FS,"3",("Restart near your week-4 weights.","Reinicia cerca de los pesos de la semana 4.")),
   (8,BUILD,FS,"2-3",("Beat last block: one more rep or a bit more weight.","Supera el bloque anterior: una repetición más o algo más de peso.")),
   (9,BUILD,FS,"2",("Keep every rep controlled.","Mantén todas las repeticiones controladas.")),
   (10,BUILD,FS,"2",("Progress where reps reached the top.","Progresa donde llegaste al tope de repeticiones.")),
   (11,("Peak","Pico"),FS,"1-2",("Take the last set of each exercise closer to the limit.","Lleva la última serie de cada ejercicio más cerca del límite.")),
   (12,DELOADR,("2 sets per exercise, weights -10%","2 series por ejercicio, pesos -10%"),"4",("Light week. Review your log and choose your next level.","Semana ligera. Revisa tu registro y elige tu siguiente nivel.")),
  ],
  iso_extra={}),
'intermediate': dict(
  name=("Intermediate","Intermedio"),
  who=("6 to 24 months of consistent lifting. You know the main lifts and want more volume and structured progression.",
       "De 6 a 24 meses entrenando con constancia. Conoces los básicos y quieres más volumen y una progresión estructurada."),
  stats=[("6-7","exercises per session","ejercicios por sesión"),("60-75","minutes per session","minutos por sesión"),("3-4","sets per exercise","series por ejercicio")],
  deloads=[6,12],
  days={
   'PA':[('bb_bench',4,'5-8','3 to 1','2-3 min',None),('db_incline',3,'8-12','2 to 1','2 min',None),('ohp_db',3,'8-12','2 to 1','2 min',None),('cable_fly',3,'12-15','2 to 0','75 s',None),('lat_raise',4,'12-20','2 to 0','60 s',None),('pushdown',3,'10-15','2 to 0','60 s',None),('oh_ext',3,'10-15','2 to 0','60 s',None)],
   'PLA':[('pullup',4,'6-10','3 to 1','2-3 min',None),('bb_row',4,'6-10','3 to 1','2 min',None),('cable_row',3,'10-12','2 to 1','90 s',None),('face_pull',3,'12-20','2 to 0','60 s',None),('ez_curl',3,'8-12','2 to 0','75 s',None),('hammer',3,'10-12','2 to 0','60 s',None)],
   'LA':[('bb_squat',4,'5-8','3 to 1','3 min',None),('rdl',3,'6-10','3 to 1','2-3 min',None),('leg_press',3,'10-15','2 to 1','2 min',None),('leg_curl',3,'10-15','2 to 0','75 s',None),('calf_stand',4,'8-12','2 to 0','75 s',None),('cable_crunch',3,'10-15','2 to 0','60 s',None)],
   'PB':[('bb_ohp',4,'5-8','3 to 1','2-3 min',None),('db_bench',3,'8-12','2 to 1','2 min',None),('dips',3,'8-12','2 to 1','2 min',None),('pec_deck',3,'12-15','2 to 0','75 s',None),('lat_raise',4,'12-20','2 to 0','60 s',None),('skull',3,'8-12','2 to 0','75 s',None),('pushdown',3,'12-15','2 to 0','60 s',None)],
   'PLB':[('lat_pd',4,'8-12','3 to 1','2 min',None),('cs_row',3,'8-12','2 to 1','2 min',None),('db_row',3,'10-12','2 to 1','90 s',None),('straight_arm',3,'12-15','2 to 0','60 s',None),('rear_fly',3,'12-20','2 to 0','60 s',None),('inc_curl',3,'10-15','2 to 0','75 s',None)],
   'LB':[('hack_squat',3,'8-12','3 to 1','2-3 min',None),('hip_thrust',4,'6-10','3 to 1','2 min',None),('split_squat',3,'8-12','2 to 1','90 s',None),('leg_ext',3,'12-15','2 to 0','75 s',None),('seated_curl',3,'8-12','2 to 0','75 s',None),('calf_seated',4,'10-15','2 to 0','60 s',None),('hang_raise',3,'10-15','2 to 0','60 s',None)],
  },
  weeks=[
   (1,("Base","Base"),FULL,"3",("Settle loads. Leave 3 clean reps in the tank.","Ajusta cargas. Deja 3 repeticiones limpias en reserva.")),
   (2,("Base","Base"),FS,"3",("Double progression: add a rep or weight where possible.","Doble progresión: suma una repetición o peso cuando puedas.")),
   (3,BUILD,FS,"2",("Closer to the work. Compounds keep 2 reps in reserve.","Más cerca del trabajo real. Los compuestos dejan 2 repeticiones en reserva.")),
   (4,BUILD,FS,"2",("Add weight where you topped the range.","Sube peso donde llegaste al tope del rango.")),
   (5,BUILD,FSX,"1-2",("Volume peak of block 1.","Pico de volumen del bloque 1.")),
   (6,DELOAD,DL,"4",("Recover. Keep the reps, drop the effort.","Recupera. Mantén las repeticiones y baja el esfuerzo.")),
   (7,("Reset","Reinicio"),FS,"3",("Restart near week-3 weights and climb again.","Reinicia cerca de los pesos de la semana 3 y vuelve a subir.")),
   (8,BUILD,FS,"2",("Beat block 1 numbers.","Supera los números del bloque 1.")),
   (9,BUILD,FS,"2",("Keep tempo controlled, 2 seconds down.","Tempo controlado, 2 segundos de bajada.")),
   (10,BUILD,FSX,"1-2",("Push progression where reps are strong.","Empuja la progresión donde las repeticiones salen fuertes.")),
   (11,("Peak","Pico"),FSX,"1 (comp) / 0-1 (iso)",("Peak week: best performance of the program.","Semana pico: el mejor rendimiento del programa.")),
   (12,DELOADR,DL,"4",("Review your log and decide: repeat or move up.","Revisa tu registro y decide: repetir o subir de nivel.")),
  ],
  iso_extra={5:1,10:1,11:1}),
'advanced': dict(
  name=("Advanced","Avanzado"),
  who=("2+ years of consistent, well-executed lifting. You track your lifts and want high volume with planned peaks and deloads.",
       "Más de 2 años entrenando con constancia y buena técnica. Registras tus levantamientos y quieres alto volumen con picos y descargas planificadas."),
  stats=[("7-8","exercises per session","ejercicios por sesión"),("70-90","minutes per session","minutos por sesión"),("3-4","sets per exercise","series por ejercicio")],
  deloads=[4,8,12],
  days={
   'PA':[('bb_bench',4,'4-8','2 to 0','3 min','1+3'),('db_incline',3,'8-12','2 to 0','2 min',None),('ohp_db',3,'8-12','2 to 0','2 min',None),('cable_fly',3,'12-15','1 to 0','75 s',None),('lat_raise',4,'12-20','1 to 0','60 s',None),('pushdown',3,'10-15','1 to 0','60 s',None),('oh_ext',3,'10-15','1 to 0','60 s',None)],
   'PLA':[('pullup',4,'5-8','2 to 0','3 min','1+3'),('bb_row',4,'5-8','2 to 0','2-3 min','1+3'),('cable_row',3,'10-12','2 to 0','90 s',None),('straight_arm',3,'12-15','1 to 0','60 s',None),('face_pull',3,'12-20','1 to 0','60 s',None),('ez_curl',3,'6-10','1 to 0','75 s',None),('hammer',3,'10-12','1 to 0','60 s',None),('shrug',3,'10-15','1 to 0','60 s',None)],
   'LA':[('bb_squat',4,'4-8','2 to 0','3-4 min','1+3'),('rdl',4,'5-8','2 to 0','3 min',None),('leg_press',3,'10-15','2 to 0','2 min',None),('leg_curl',4,'8-12','1 to 0','75 s',None),('leg_ext',3,'12-15','1 to 0','75 s',None),('calf_stand',4,'8-12','1 to 0','75 s',None),('cable_crunch',3,'10-15','1 to 0','60 s',None)],
   'PB':[('bb_ohp',4,'4-8','2 to 0','3 min','1+3'),('db_bench',3,'8-12','2 to 0','2 min',None),('dips',3,'8-12','2 to 0','2 min',None),('pec_deck',3,'12-15','1 to 0','75 s',None),('lat_raise',4,'12-20','1 to 0','60 s',None),('skull',3,'8-12','1 to 0','75 s',None),('pushdown',3,'12-15','1 to 0','60 s',None)],
   'PLB':[('lat_pd',4,'8-12','2 to 0','2 min',None),('cs_row',4,'8-12','2 to 0','2 min',None),('db_row',3,'10-12','2 to 0','90 s',None),('rear_fly',4,'12-20','1 to 0','60 s',None),('preacher',3,'8-12','1 to 0','75 s',None),('inc_curl',3,'10-15','1 to 0','75 s',None),('shrug',3,'10-15','1 to 0','60 s',None)],
   'LB':[('hack_squat',4,'6-10','2 to 0','3 min',None),('hip_thrust',4,'6-10','2 to 0','2-3 min',None),('split_squat',3,'8-12','2 to 0','90 s',None),('seated_curl',3,'10-15','1 to 0','75 s',None),('leg_ext',3,'12-20','1 to 0','75 s',None),('hip_abd',3,'15-20','1 to 0','60 s',None),('calf_seated',4,'10-15','1 to 0','60 s',None),('hang_raise',3,'10-15','1 to 0','60 s',None)],
  },
  weeks=[
   (1,("Base","Base"),FULL,"3",("Settle loads and tempo.","Ajusta cargas y tempo.")),
   (2,BUILD,FS,"2",("Add load where you topped the range.","Sube carga donde llegaste al tope del rango.")),
   (3,BUILD,FSX,"1-2",("Volume climbs. Keep technique strict.","El volumen sube. Mantén la técnica estricta.")),
   (4,DELOAD,DL,"4",("Recover so block 2 starts fresh.","Recupera para empezar fresco el bloque 2.")),
   (5,BUILD,FSX,"2",("Restart near week-2 weights.","Reinicia cerca de los pesos de la semana 2.")),
   (6,BUILD,FSX,"1-2",("Beat block 1 numbers.","Supera los números del bloque 1.")),
   (7,("Overreach","Sobrecarga"),("Full sets, +1 set on isolation work. Optional: 1 intensity technique per session","Series completas, +1 serie en aislamiento. Opcional: 1 técnica de intensidad por sesión"),"1 (comp) / 0-1 (iso)",("Hardest week of block 2.","Semana más dura del bloque 2.")),
   (8,DELOAD,DL,"4",("Recover. Fatigue clears, fitness stays.","Recupera. La fatiga baja y la forma se mantiene.")),
   (9,BUILD,FSX,"2",("Restart near week-5 weights.","Reinicia cerca de los pesos de la semana 5.")),
   (10,BUILD,FSX,"1-2",("Optional intensity technique on last isolation set.","Técnica de intensidad opcional en la última serie de aislamiento.")),
   (11,("Peak","Pico"),FSX,"1 (comp) / 0 (iso)",("Peak week: best performance of the program.","Semana pico: el mejor rendimiento del programa.")),
   (12,DELOADR,DL,"4",("Review your log and plan the next cycle.","Revisa tu registro y planifica el siguiente ciclo.")),
  ],
  iso_extra={3:1,5:1,6:1,7:1,9:1,10:1,11:1}),
}
