#!/usr/bin/env python3
"""Páginas de búsqueda (SEO) de DAZ Performance para EE. UU., en inglés y en español.
Cada página es de un solo idioma, apunta a lo que busca la gente y lleva a la prueba gratis (start.html)
y a los planes con los enlaces de pago que ya existen. Solo librería estándar."""
import html
import json
import os

SITE = "https://dazperformance.com"
PAY = {
    "sup": "https://buy.stripe.com/9B614oafibGQbmKgX41gZ0Z",
    "train": "https://buy.stripe.com/cNi3cw87acKU8ay22a1gZ0X",
    "nutri": "https://buy.stripe.com/4gM8wQ7365is9eC5em1gZ0Y",
    "full": "https://buy.stripe.com/fZueVefzC9yI0I66iq1gY2W",
}

T = {
    "en": {
        "trial": "Start your 7-day free trial", "plans": "See plans", "nocard": "No card · No commitment · Cancel anytime",
        "how": "How it works", "steps": [("Tell us your goal", "Weight, goal and the days you can train. One minute."),
                                         ("Get your plan every morning", "Your workout, meals in grams and supplements arrive privately on Telegram."),
                                         ("Weekly check-in", "Answer 7 quick questions each week. Your coach reviews them and adjusts the plan.")],
        "plans_t": "Plans", "per": "/mo", "eur": "Billed in euros by Stripe; your bank converts it to dollars automatically.",
        "p": [("🎁", "Free trial", "$0 · 7 days", "Full plan on Telegram for 7 days", "start.html?lang=en", "Start free"),
              ("💊", "Supplements Pack", "€1.99", "Your supplements with doses and timing", PAY["sup"], "Choose"),
              ("🏋️", "Training Pack", "€2.99", "Your daily workout on Telegram", PAY["train"], "Choose"),
              ("🍽️", "Nutrition Pack", "€2.99", "Your daily meal plan in grams and macros", PAY["nutri"], "Choose"),
              ("⭐", "Complete Pack", "€4.99", "Training + nutrition + supplements + weekly check-in", PAY["full"], "Get full coaching")],
        "coach": "Your coach's qualifications", "creds": ["Master's in Sports Nutrition", "Certified Personal Trainer", "Sports Coaching", "Sports Supplementation"],
        "faq": "FAQ", "home": "index.html", "other": "Ver en español", "disc": "Guidance for healthy adults. It does not replace medical advice.",
    },
    "es": {
        "trial": "Empieza gratis 7 días", "plans": "Ver planes", "nocard": "Sin tarjeta · Sin permanencia · Cancela cuando quieras",
        "how": "Cómo funciona", "steps": [("Cuéntanos tu objetivo", "Peso, objetivo y los días que puedes entrenar. Un minuto."),
                                          ("Recibe tu plan cada mañana", "Tu entrenamiento, tu menú en gramos y tus suplementos te llegan en privado por Telegram."),
                                          ("Revisión semanal", "Cada semana respondes 7 preguntas rápidas. Tu coach las revisa y ajusta el plan.")],
        "plans_t": "Planes", "per": "/mes", "eur": "Se cobra en euros con Stripe; si pagas desde EE. UU., tu banco lo convierte a dólares solo.",
        "p": [("🎁", "Prueba gratis", "0 € · 7 días", "El plan completo en Telegram durante 7 días", "start.html?lang=es", "Empezar gratis"),
              ("💊", "Pack Suplementos", "1,99 €", "Tus suplementos con dosis y horario", PAY["sup"], "Elegir"),
              ("🏋️", "Pack Entrenamiento", "2,99 €", "Tu entrenamiento diario en Telegram", PAY["train"], "Elegir"),
              ("🍽️", "Pack Nutrición", "2,99 €", "Tu menú diario en gramos y tus macros", PAY["nutri"], "Elegir"),
              ("⭐", "Pack Completo", "4,99 €", "Entreno + nutrición + suplementos + revisión semanal", PAY["full"], "Quiero el coaching completo")],
        "coach": "Formación de tu coach", "creds": ["Máster en Nutrición Deportiva", "Entrenador Personal certificado", "Coaching Deportivo", "Suplementación Deportiva"],
        "faq": "Preguntas frecuentes", "home": "index.html", "other": "View in English", "disc": "Orientación para adultos sanos. No sustituye el consejo médico.",
    },
}

PAGES = [
    {"file": "online-personal-trainer.html", "lang": "en", "pair": "entrenador-personal-online.html",
     "title": "Affordable Online Personal Trainer from €1.99/mo | DAZ Performance",
     "desc": "A certified online personal trainer on your phone: a daily workout for your goal and schedule, weekly check-ins and coach messages on Telegram. 7-day free trial.",
     "kicker": "Online personal training", "h1": "An online personal trainer that fits your budget",
     "lead": "Get a workout built for your goal and the days you can train, delivered every morning on Telegram, with weekly check-ins from a certified coach. Ideal if you train at a gym in Miami, New York, Los Angeles or anywhere in the U.S.",
     "points": [("Built for your schedule", "3, 4, 5 or 6 training days a week. Sets, reps, rest and technique for every exercise."),
                ("Real progression", "Your plan moves with you: update your weight with /peso and your coach adjusts the load and volume."),
                ("Much cheaper than in-person", "A full coaching plan costs less per month than a single gym session with a trainer.")],
     "faq": [("Is this a real personal trainer or an app?", "Your plan is designed with your data and reviewed weekly by a certified personal trainer with a Master's in Sports Nutrition. You can message your coach on Telegram."),
             ("Do I need a gym?", "The plan is designed for the gym. If you train at home, tell your coach and the exercises are adapted."),
             ("How do I cancel?", "Anytime, no commitment: email contacto@dazperformance.com or message us on Telegram.")]},
    {"file": "online-nutrition-coach.html", "lang": "en", "pair": "nutricionista-deportivo-online.html",
     "title": "Online Nutrition Coach & Macro Meal Plan from €2.99/mo | DAZ Performance",
     "desc": "Personalized macros and a daily meal plan in grams for fat loss or muscle gain, from a coach with a Master's in Sports Nutrition. Delivered on Telegram. 7 days free.",
     "kicker": "Online nutrition coaching", "h1": "Your macros and meal plan, done for you every day",
     "lead": "Stop guessing. Get calories and macros calculated for your body and goal, plus a daily meal plan in grams with regular grocery-store food, delivered on Telegram and adjusted every week.",
     "points": [("Fat loss or muscle gain", "Calories set for your goal: cut, lean bulk or recomposition."),
                ("Meals in grams", "Exactly how much chicken, rice, eggs or oats to weigh. Easy recipes included."),
                ("Adjusted weekly", "Your weekly check-in (weight, sleep, energy, diet) tells your coach what to change.")],
     "faq": [("Is this a medical diet?", "No. It is sports nutrition coaching for healthy adults. If you have a medical condition, check with your doctor first."),
             ("Can I eat foods I like?", "Yes. Tell your coach on Telegram what you don't eat and the menu is adapted."),
             ("What does it cost?", "The Nutrition Pack is €2.99/mo; the Complete Pack with training and supplements is €4.99/mo. 7 days free first.")]},
    {"file": "workout-and-meal-plan.html", "lang": "en", "pair": "plan-de-entrenamiento-y-dieta.html",
     "title": "Personalized Workout and Meal Plan on Your Phone | DAZ Performance",
     "desc": "A custom workout and meal plan for your goal, sent every morning on Telegram: workouts, macros, meals in grams and supplements. 7-day free trial, then from €1.99/mo.",
     "kicker": "Custom workout + meal plan", "h1": "A workout and meal plan made for you, not a template",
     "lead": "Training, nutrition and supplements in one plan, calculated with your weight, goal and training days. Every morning it's on your phone; every week it gets better.",
     "points": [("Everything in one place", "Today's workout, today's meals and today's supplements in one Telegram message."),
                ("Science-based", "Built on evidence about hypertrophy, fat loss and supplements. No fads."),
                ("Free tools too", "Macro calculator, 838 exercises with technique and a 120-topic guide, free forever.")],
     "faq": [("What happens after 7 days?", "Nothing is charged automatically. If you like it, choose a pack. If not, you just stop getting the plan."),
             ("Do I need to download an app?", "Only Telegram, which is free. Your plan arrives as a private message."),
             ("Is it in English?", "Yes. The whole plan, the bot and the website are available in English and Spanish.")]},
    {"file": "entrenador-personal-online.html", "lang": "es", "pair": "online-personal-trainer.html",
     "title": "Entrenador Personal Online Barato desde 1,99 €/mes | DAZ Performance",
     "desc": "Entrenador personal online certificado en tu móvil: rutina diaria para tu objetivo y tus días, revisión semanal y mensajes con tu coach por Telegram. 7 días gratis.",
     "kicker": "Entrenamiento personal online", "h1": "Un entrenador personal online que cabe en tu bolsillo",
     "lead": "Recibe cada mañana en Telegram una rutina hecha para tu objetivo y los días que puedes entrenar, con revisión semanal de un coach certificado. Para hispanos en Miami, Houston, Los Ángeles, Nueva York o cualquier lugar de EE. UU. y España.",
     "points": [("Hecho a tu horario", "3, 4, 5 o 6 días a la semana. Series, repeticiones, descansos y técnica de cada ejercicio."),
                ("Progresión real", "Tu plan avanza contigo: actualiza tu peso con /peso y tu coach ajusta cargas y volumen."),
                ("Mucho más barato que en persona", "Un mes de coaching completo cuesta menos que una sola sesión con entrenador en el gimnasio.")],
     "faq": [("¿Es un entrenador de verdad o una app?", "Tu plan se diseña con tus datos y lo revisa cada semana un entrenador personal certificado con máster en nutrición deportiva. Puedes escribirle por Telegram."),
             ("¿Necesito gimnasio?", "El plan está pensado para gimnasio. Si entrenas en casa, díselo a tu coach y adaptamos los ejercicios."),
             ("¿Cómo cancelo?", "Cuando quieras, sin permanencia: escribe a contacto@dazperformance.com o por Telegram.")]},
    {"file": "nutricionista-deportivo-online.html", "lang": "es", "pair": "online-nutrition-coach.html",
     "title": "Nutricionista Deportivo Online: Dieta y Macros desde 2,99 €/mes | DAZ Performance",
     "desc": "Macros personalizados y menú diario en gramos para perder grasa o ganar músculo, de un coach con máster en nutrición deportiva. Por Telegram. 7 días gratis.",
     "kicker": "Asesoría de nutrición deportiva online", "h1": "Tu dieta y tus macros, hechos para ti cada día",
     "lead": "Deja de adivinar. Recibe tus calorías y macros calculados para tu cuerpo y tu objetivo, y un menú diario en gramos con comida normal del supermercado, en Telegram y ajustado cada semana.",
     "points": [("Perder grasa o ganar músculo", "Calorías según tu objetivo: definición, volumen limpio o recomposición."),
                ("Menú en gramos", "Cuánto pollo, arroz, huevos o avena pesar exactamente. Con recetas fáciles."),
                ("Ajustado cada semana", "Tu revisión semanal (peso, sueño, energía, dieta) le dice a tu coach qué cambiar.")],
     "faq": [("¿Es una dieta médica?", "No. Es asesoría de nutrición deportiva para adultos sanos. Si tienes una enfermedad, consulta antes con tu médico."),
             ("¿Puedo comer lo que me gusta?", "Sí. Dile a tu coach por Telegram lo que no comes y adaptamos el menú."),
             ("¿Cuánto cuesta?", "El Pack Nutrición cuesta 2,99 €/mes y el Pack Completo, con entrenamiento y suplementos, 4,99 €/mes. Primero, 7 días gratis.")]},
    {"file": "plan-de-entrenamiento-y-dieta.html", "lang": "es", "pair": "workout-and-meal-plan.html",
     "title": "Plan de Entrenamiento y Dieta Personalizado en tu Móvil | DAZ Performance",
     "desc": "Rutina y dieta personalizadas para tu objetivo, cada mañana en Telegram: entrenamiento, macros, menú en gramos y suplementos. 7 días gratis y después desde 1,99 €/mes.",
     "kicker": "Rutina + dieta personalizadas", "h1": "Un plan de entrenamiento y dieta hecho para ti, no una plantilla",
     "lead": "Entrenamiento, nutrición y suplementos en un solo plan, calculado con tu peso, tu objetivo y tus días de entreno. Cada mañana en tu móvil; cada semana, mejor.",
     "points": [("Todo en un sitio", "El entreno, las comidas y los suplementos del día en un solo mensaje de Telegram."),
                ("Con base científica", "Basado en la evidencia sobre hipertrofia, pérdida de grasa y suplementos. Sin modas."),
                ("Herramientas gratis", "Calculadora de macros, 838 ejercicios con técnica y una guía de 120 temas, gratis siempre.")],
     "faq": [("¿Qué pasa después de los 7 días?", "No se cobra nada solo. Si te gusta, eliges un pack. Si no, dejas de recibir el plan."),
             ("¿Tengo que descargar una app?", "Solo Telegram, que es gratis. Tu plan llega como mensaje privado."),
             ("¿Está en español?", "Sí. El plan, el bot y la web están en español y en inglés.")]},
]

# Rutina Push Pull Legs (lo pide el informe del director: «push pull legs routine» cubría 0 % y «rutina push pull legs» 25 %).
# Ejemplo de programación general (series y repeticiones habituales), no datos de clientes ni cifras inventadas.
PPL = {
    "en": [
        ("Push · chest, shoulders, triceps", [("Bench press", "4 × 6-8", None), ("Overhead press", "3 × 8-10", None),
                                              ("Triceps dips", "3 × 8-12", None), ("Lateral raises", "3 × 12-15", None)]),
        ("Pull · back, biceps", [("Pull-ups (or lat pulldown)", "4 × 6-10", None), ("Barbell row", "3 × 8-10", None),
                                 ("Lat pulldown", "3 × 10-12", None), ("Biceps curl", "3 × 10-12", None)]),
        ("Legs · quads, hamstrings, glutes, calves", [("Barbell back squat", "4 × 6-8", None), ("Leg press", "3 × 10-12", None),
                                                      ("Lunges", "3 × 10 per leg", None), ("Hip thrust", "3 × 8-12", None),
                                                      ("Standing calf raises", "4 × 12-15", None), ("Plank", "3 × 30-45 s", None)]),
    ],
    "es": [
        ("Push (empuje) · pecho, hombro, tríceps", [("Press de banca", "4 × 6-8", "ejercicio-press-banca.html"),
                                                    ("Press militar", "3 × 8-10", "ejercicio-press-militar.html"),
                                                    ("Fondos de tríceps", "3 × 8-12", "ejercicio-fondos-triceps.html"),
                                                    ("Elevaciones laterales", "3 × 12-15", "ejercicio-elevaciones-laterales.html")]),
        ("Pull (tirón) · espalda, bíceps", [("Dominadas (o jalón al pecho)", "4 × 6-10", "ejercicio-dominadas.html"),
                                            ("Remo con barra", "3 × 8-10", "ejercicio-remo-barra.html"),
                                            ("Jalón al pecho", "3 × 10-12", "ejercicio-jalon-pecho.html"),
                                            ("Curl de bíceps", "3 × 10-12", "ejercicio-curl-biceps.html")]),
        ("Legs (pierna) · cuádriceps, femoral, glúteo, gemelo", [("Sentadilla con barra", "4 × 6-8", "ejercicio-sentadilla-barra.html"),
                                                                 ("Prensa de piernas", "3 × 10-12", "ejercicio-prensa-piernas.html"),
                                                                 ("Zancadas", "3 × 10 por pierna", "ejercicio-zancadas.html"),
                                                                 ("Hip thrust", "3 × 8-12", "ejercicio-hip-thrust.html"),
                                                                 ("Gemelos de pie", "4 × 12-15", "ejercicio-gemelos-pie.html"),
                                                                 ("Plancha", "3 × 30-45 s", "ejercicio-plancha.html")]),
    ],
}
PPL_T = {
    "en": {"h": "A sample Push Pull Legs routine", "ex": "Exercise", "sr": "Sets × reps",
           "week": "How to schedule it", "w3": "3 days (beginners): Mon Push · Wed Pull · Fri Legs. Each muscle once a week.",
           "w6": "6 days (intermediate): Push · Pull · Legs · Push · Pull · Legs · rest. Each muscle twice a week.",
           "rules": "Rest 2-3 min on the big lifts and 60-90 s on the rest. Stop 1-3 reps before failure. When you hit the top of the rep range on every set, add a little weight next time.",
           "more": [("calculadoras.html", "Free macro and 1RM calculators"), ("rutina.html", "Free routine builder")],
           "note": "This is a general template. Your 7-day free plan adapts the exercises, sets and loads to your goal, level and schedule."},
    "es": {"h": "Ejemplo de rutina Push Pull Legs", "ex": "Ejercicio", "sr": "Series × repeticiones",
           "week": "Cómo repartirla en la semana", "w3": "3 días (principiantes): lunes Push · miércoles Pull · viernes Legs. Cada músculo una vez por semana.",
           "w6": "6 días (intermedios): Push · Pull · Legs · Push · Pull · Legs · descanso. Cada músculo dos veces por semana.",
           "rules": "Descansa 2-3 min en los ejercicios grandes y 60-90 s en el resto. Para 1-3 repeticiones antes del fallo. Cuando llegues al máximo de repeticiones en todas las series, sube un poco el peso la siguiente vez.",
           "more": [("guia-sobrecarga-progresiva-y-doble-progresion.html", "Guía: sobrecarga progresiva y doble progresión"),
                    ("guia-rir-y-rpe-medir-el-esfuerzo.html", "Guía: RIR y RPE para medir el esfuerzo"),
                    ("guia-frecuencia-de-entrenamiento-por-musculo.html", "Guía: frecuencia por músculo"),
                    ("rutina.html", "Crea tu rutina gratis")],
           "note": "Es una plantilla general. Tu plan gratis de 7 días adapta ejercicios, series y cargas a tu objetivo, tu nivel y tus días."},
}

PAGES += [
    {"file": "push-pull-legs-routine.html", "lang": "en", "pair": "rutina-push-pull-legs.html", "routine": True, "no_creds": True,
     "title": "Push Pull Legs Routine: Free 3 & 6-Day PPL Plan | DAZ Performance",
     "desc": "A free Push Pull Legs (PPL) routine with sets and reps for 3 or 6 days a week, plus how to progress. Want it adapted to you? Try your plan free for 7 days.",
     "kicker": "Push Pull Legs (PPL)", "h1": "Push Pull Legs routine: the free 3 and 6-day plan",
     "lead": "Push Pull Legs splits your training into three days: pushing muscles (chest, shoulders, triceps), pulling muscles (back, biceps) and legs. Below is a complete sample routine you can use today, and how to run it 3 or 6 days a week.",
     "points": [("Simple to follow", "Every day has one clear job, so you always know what to train and in what order."),
                ("Fits your week", "Run it 3 days a week to start, or 6 days to train every muscle twice."),
                ("Made for you, free for 7 days", "Your free plan adapts this routine to your goal, level and training days, every morning on Telegram.")],
     "faq": [("Is Push Pull Legs good for beginners?", "Yes, on 3 days a week. Once you recover well and progress every week, you can move to 6 days."),
             ("3 or 6 days a week?", "3 days hits each muscle once a week; 6 days hits each muscle twice. Choose the one you can keep up every week."),
             ("Can I do it at home?", "The sample is for the gym. In your free plan, tell your coach you train at home and the exercises are adapted."),
             ("What happens after the 7-day free trial?", "Nothing is charged automatically. If you like it, choose a pack. If not, you just stop getting the plan.")]},
    {"file": "rutina-push-pull-legs.html", "lang": "es", "pair": "push-pull-legs-routine.html", "routine": True, "no_creds": True,
     "title": "Rutina Push Pull Legs (PPL) gratis de 3 y 6 días | DAZ Performance",
     "desc": "Rutina Push Pull Legs (PPL) gratis con series y repeticiones para 3 o 6 días por semana y cómo progresar. ¿La quieres adaptada a ti? Prueba tu plan 7 días gratis.",
     "kicker": "Push Pull Legs (PPL)", "h1": "Rutina Push Pull Legs: el plan gratis de 3 y 6 días",
     "lead": "La rutina Push Pull Legs divide el entrenamiento en tres días: empuje (pecho, hombro y tríceps), tirón (espalda y bíceps) y pierna. Aquí tienes una rutina completa de ejemplo para usar hoy y cómo hacerla 3 o 6 días por semana.",
     "points": [("Fácil de seguir", "Cada día tiene una tarea clara: sabes siempre qué entrenar y en qué orden."),
                ("Se adapta a tu semana", "Empieza con 3 días por semana o haz 6 para entrenar cada músculo dos veces."),
                ("Hecha para ti, 7 días gratis", "Tu plan gratis adapta esta rutina a tu objetivo, tu nivel y tus días, cada mañana en Telegram.")],
     "faq": [("¿La rutina Push Pull Legs sirve para principiantes?", "Sí, con 3 días por semana. Cuando recuperes bien y progreses cada semana, puedes pasar a 6 días."),
             ("¿3 o 6 días por semana?", "Con 3 días entrenas cada músculo una vez por semana; con 6, dos veces. Elige la que puedas mantener todas las semanas."),
             ("¿Puedo hacerla en casa?", "El ejemplo es para gimnasio. En tu plan gratis, dile a tu coach que entrenas en casa y adaptamos los ejercicios."),
             ("¿Qué pasa después de los 7 días gratis?", "No se cobra nada solo. Si te gusta, eliges un pack. Si no, dejas de recibir el plan.")]},
]


# Dosis de creatina (EE. UU.): todo sale de las guías ya publicadas guia-creatina-carga-mantenimiento-y-mitos.html
# y guia-creatina-que-es-y-formas.html (texto en inglés de esas guías); solo se añaden las libras junto a los kilos.
CREATINE_BODY = (
    '<section class="s" id="dosage"><div class="w"><h2>Creatine dosage at a glance</h2>'
    '<table class="rt"><tr><th>Phase</th><th>Dose</th><th>Duration</th><th>Timing</th></tr>'
    '<tr><td>Maintenance (what most people need)</td><td>3-5 g/day</td><td>Ongoing</td><td>Near training or with a meal</td></tr>'
    '<tr><td>Slow loading</td><td>3-5 g/day from day one</td><td>3-4 weeks to saturate</td><td>One daily dose</td></tr>'
    '<tr><td>Fast loading (optional)</td><td>20 g/day in 4 doses of 5 g</td><td>5-7 days, then maintenance</td><td>Spread through the day</td></tr></table>'
    '<div class="g3" style="margin-top:22px">'
    '<div class="c"><h3>Fast loading</h3><p>About 20 grams a day, or 0.3 grams per kilo (about 0.14 grams per pound), split into four 5 gram doses, for five to seven days. That fills your stores within a week. You then switch to maintenance, with 3 to 5 grams a day in a single dose. It is useful if you want to feel the effect quickly, for example before a competition.</p></div>'
    '<div class="c best"><h3>Slow loading (our pick for most people)</h3><p>Take the maintenance dose, 3 to 5 grams daily, from day one. It takes about three or four weeks to fill your stores, but the end result is the same and there is less risk of an upset stomach or early water retention. One teaspoon a day and done.</p></div>'
    '<div class="c"><h3>When to take it</h3><p>The most important thing is to take it every day, rest days included. The exact time matters little. Some studies show a slight edge when taken close to training, before or after, with a meal containing carbs and protein. If that is a hassle, take it whenever you remember, for example with breakfast.</p></div>'
    '</div></div></section>'
    '<section class="s"><div class="w"><h2>Which creatine to buy</h2>'
    '<p class="lead">Monohydrate is the most researched, effective and affordable form, and other forms have not proven to be better. Micronized is simply monohydrate ground finer so it mixes better.</p>'
    '<table class="rt"><tr><th>Form</th><th>Research</th><th>Price</th><th>Evidence</th></tr>'
    '<tr><td>Monohydrate</td><td>Hundreds of studies</td><td>Low</td><td>A</td></tr>'
    '<tr><td>Micronized</td><td>Same as monohydrate</td><td>Low</td><td>A</td></tr>'
    '<tr><td>Hydrochloride (HCl)</td><td>Few</td><td>High</td><td>C</td></tr>'
    '<tr><td>Buffered</td><td>Few, no advantage</td><td>High</td><td>C</td></tr>'
    '<tr><td>Ethyl ester</td><td>Performs worse</td><td>High</td><td>C</td></tr></table>'
    '<p class="note" style="margin-top:14px">DAZ coach tip: look for creatine monohydrate on the label, ideally with a quality seal such as Creapure, and do not pay extra for fancy names. Keep it next to the coffee maker or your toothbrush so you never miss a dose.</p>'
    '</div></section>'
    '<section class="s"><div class="w"><h2>Myths and who responds best</h2><div class="g3">'
    '<div class="c"><h3>Common myths</h3><p>It does not harm the kidneys in healthy people at recommended doses. It is not a steroid or a banned substance. You do not need to cycle off it every few weeks. Caffeine does not cancel it out if you take them at different times. And it works equally well in women.</p></div>'
    '<div class="c"><h3>The first pounds are water</h3><p>The initial weight gain of one or two kilos (about 2 to 4 lb) is water inside the muscle, not fat or puffiness under the skin.</p></div>'
    '<div class="c"><h3>Who responds best</h3><p>People with low starting levels, such as vegetarians or those who eat little meat and fish, usually notice more effect. Muscle has a storage ceiling, so more than the recommended dose brings no extra benefit. Try it for at least a month before judging how you respond.</p></div>'
    '</div><p class="note" style="margin-top:14px">Check with your doctor before using it if you have a medical condition, are pregnant or take medication.</p>'
    '<div class="ctas" style="margin-top:18px"><a class="b g" href="start.html?lang=en">🎁 Get your supplement plan free for 7 days</a></div>'
    '<p class="note more" style="margin-top:8px"><a href="guia-creatina-carga-mantenimiento-y-mitos.html?lang=en">Full guide: loading, maintenance and myths</a> · '
    '<a href="guia-creatina-que-es-y-formas.html?lang=en">Full guide: what creatine is and which form to choose</a> · <a href="calculadoras.html">Free macro and 1RM calculators</a></p>'
    '</div></section>')

PAGES += [
    {"file": "creatine-dosage.html", "lang": "en", "pair": "guia-creatina-carga-mantenimiento-y-mitos.html", "no_creds": True, "body": CREATINE_BODY,
     "title": "Creatine Dosage: How Much Per Day, Loading & Timing | DAZ Performance",
     "desc": "How much creatine to take: 3-5 g a day, or an optional 20 g/day loading phase for 5-7 days. When to take it, which form to buy and the myths. Free 7-day plan.",
     "kicker": "Supplements · Creatine", "h1": "Creatine dosage: how much to take per day",
     "lead": "Take 3 to 5 grams of creatine monohydrate every day, rest days included. A loading phase of 20 grams a day for 5 to 7 days is optional: it fills your muscles faster, but the end result is the same. Here is the full dosage, when to take it and which creatine to buy.",
     "points": [("One simple daily dose", "3 to 5 g a day, every day. Consistency matters more than the exact time."),
                ("Loading is optional", "Fast loading takes about a week; slow loading reaches the same result in 3 to 4 weeks."),
                ("Your supplements, free for 7 days", "Your free plan includes your supplements with doses and timing, every morning on Telegram.")],
     "faq": [("How much creatine should I take per day?", "3 to 5 grams a day, every day, including rest days. Optionally, you can start with a loading phase of 20 grams a day split into four 5 gram doses for 5 to 7 days."),
             ("Do I need a loading phase?", "No. Taking 3 to 5 grams a day from day one fills your stores in about 3 to 4 weeks with the same end result, and with less risk of an upset stomach or early water retention."),
             ("When should I take creatine?", "Every day; the exact time matters little. Some studies show a slight edge close to training with a meal containing carbs and protein, but taking it whenever you remember works."),
             ("Is creatine bad for your kidneys?", "It does not harm the kidneys in healthy people at recommended doses. Check with your doctor before using it if you have a medical condition, are pregnant or take medication."),
             ("Does creatine make you gain weight?", "The initial gain of one or two kilos (about 2 to 4 lb) is water inside the muscle, not fat."),
             ("Which type of creatine is best?", "Monohydrate: it is the most researched, effective and affordable form. Micronized monohydrate mixes better; pricier forms have not proven to be superior."),
             ("What happens after the 7-day free trial?", "Nothing is charged automatically. If you like it, choose a pack. If not, you just stop getting the plan.")]},
]


# Proteína al día (EE. UU., «how much protein per day»): cifras del texto en inglés de las guías ya publicadas
# guia-cuanta-proteina-y-cuando-tomarla.html y guia-proteina-por-kilo-segun-objetivo.html; solo se añaden
# las libras (1 kg = 2,2046 lb) y los ejemplos en libras calculados con esos mismos rangos.
PROTEIN_BODY = (
    '<section class="s" id="protein"><div class="w"><h2>Daily protein by goal</h2>'
    '<table class="rt"><tr><th>Profile</th><th>g per kg per day</th><th>g per lb per day</th><th>Per serving</th></tr>'
    '<tr><td>Sedentary</td><td>0.8</td><td>about 0.36</td><td>20-25 g</td></tr>'
    '<tr><td>Endurance (runners, cyclists)</td><td>1.2-1.6</td><td>about 0.55-0.73</td><td>20-30 g</td></tr>'
    '<tr><td>Strength training, maintenance</td><td>1.3-1.8</td><td>about 0.6-0.8</td><td>20-40 g</td></tr>'
    '<tr><td>Strength, muscle gain</td><td>1.6-2.2</td><td>about 0.73-1.0</td><td>0.25-0.5 g/kg</td></tr>'
    '<tr><td>Strength, calorie deficit</td><td>1.6-2.4</td><td>about 0.73-1.1</td><td>30-40 g</td></tr>'
    '<tr><td>Vegan athlete</td><td>1.6-2.5</td><td>about 0.73-1.1</td><td>20-40 g</td></tr></table>'
    '<h3 style="margin-top:26px">Examples in pounds (lifting to build muscle, 1.6-2.2 g/kg)</h3>'
    '<table class="rt"><tr><th>Body weight</th><th>Protein per day</th><th>In 4 meals</th></tr>'
    '<tr><td>130 lb (59 kg)</td><td>94-130 g</td><td>about 24-32 g each</td></tr>'
    '<tr><td>150 lb (68 kg)</td><td>109-150 g</td><td>about 27-37 g each</td></tr>'
    '<tr><td>180 lb (82 kg)</td><td>131-180 g</td><td>about 33-45 g each</td></tr>'
    '<tr><td>200 lb (91 kg)</td><td>145-200 g</td><td>about 36-50 g each</td></tr></table>'
    '<p class="note" style="margin-top:14px">DAZ coach tip: multiply your body weight in kilos by 2 (or your weight in pounds by about 0.9) and that is your daily protein target in grams; divide it by four meals and you will know exactly how much to put on each plate.</p>'
    '</div></section>'
    '<section class="s"><div class="w"><h2>How to spread it through the day</h2><div class="g3">'
    '<div class="c"><h3>4 or 5 servings</h3><p>Muscle responds better to several moderate servings than to one huge one. The best results have come from eating 0.25 to 0.5 grams per kilo, about 20 to 40 grams, every three to four hours: eggs, meat, fish, dairy, legumes or a shake when you fall short.</p></div>'
    '<div class="c"><h3>The anabolic window is hours, not minutes</h3><p>If you ate protein in the hours before, you have plenty of leeway. The sensible approach is a protein serving within two hours before or after training. If you train fasted, do not delay your post-workout meal too long. A pre-bed serving adds up and supports recovery.</p></div>'
    '<div class="c"><h3>Dieting, overweight and vegans</h3><p>In a calorie deficit protein goes up (1.6 to 2.4 g/kg) to preserve muscle, and it is the most filling macronutrient. With overweight, calculate from your goal weight, not your total weight. Vegans should aim for the top of the range, because plant protein is digested slightly less well.</p></div>'
    '</div><p class="note" style="margin-top:14px">In healthy people, amounts up to 2.2 grams per kilo have shown no risk to the liver or kidneys. Going beyond about 2.4 g per kilo at maintenance brings no extra muscle benefit. Check with your doctor first if you have a medical condition, are pregnant or take medication.</p>'
    '<div class="ctas" style="margin-top:18px"><a class="b g" href="start.html?lang=en">🎁 Get your meal plan in grams free for 7 days</a></div>'
    '<p class="note more" style="margin-top:8px"><a href="guia-cuanta-proteina-y-cuando-tomarla.html?lang=en">Full guide: how much protein you need and when to take it</a> · '
    '<a href="guia-proteina-por-kilo-segun-objetivo.html?lang=en">Full guide: protein per kilo for your goal</a> · <a href="calculadoras.html">Free macro calculator</a> · <a href="creatine-dosage.html">Creatine dosage</a></p>'
    '</div></section>')

# Rutina de gimnasio para principiantes (lo pide el informe del director): cuerpo completo 3 días, la recomendación
# que ya da la web (faq.html y articulos.py «principiante-primer-mes»); rangos de las guías publicadas
# (umbral de carga: 10-12 rep en principiantes; plan de inicio: 2 series x 12-15 → 3 series x 10-12; frecuencia:
# volver a estimular el músculo cada 2-3 días; RIR; sin test de 1RM en principiantes). Plantilla general, no datos de clientes.
BEG = {
    "es": {"h": "Rutina de ejemplo: cuerpo completo 3 días", "ex": "Ejercicio", "sr": "Series × repeticiones",
           "days": [("Día A · lunes y viernes", [("Sentadilla con barra", "3 × 10-12", "ejercicio-sentadilla-barra.html"),
                                                 ("Press de banca", "3 × 10-12", "ejercicio-press-banca.html"),
                                                 ("Remo con barra", "3 × 10-12", "ejercicio-remo-barra.html"),
                                                 ("Plancha", "3 × 20-30 s", "ejercicio-plancha.html")]),
                    ("Día B · miércoles", [("Peso muerto", "3 × 8-10", "ejercicio-peso-muerto.html"),
                                           ("Press militar", "3 × 10-12", "ejercicio-press-militar.html"),
                                           ("Jalón al pecho", "3 × 10-12", "ejercicio-jalon-pecho.html"),
                                           ("Zancadas", "2 × 10 por pierna", "ejercicio-zancadas.html")]),
                    ],
           "alt": ("La semana siguiente", "Cambia el orden: lunes y viernes Día B, miércoles Día A. Sigue alternando A-B-A / B-A-B cada semana."),
           "plan_h": "Tus primeras 8 semanas",
           "plan": [("Semanas 1-2", "2 series × 12-15 con poco peso: aprende la técnica de cada ejercicio."),
                    ("Semanas 3-4", "2-3 series por ejercicio; sube un poco el peso cuando todas las series salgan bien."),
                    ("Semanas 5-6", "3 series × 10-12, como en la tabla."),
                    ("Semanas 7-8", "3 series con algo más de carga cada semana.")],
           "rules": "Entrena lunes, miércoles y viernes: cada músculo recibe estímulo cada 2 o 3 días, justo cuando la síntesis de proteína vuelve a bajar. Descansa 1-2 minutos entre series y termina cada serie con 2 o 3 repeticiones de reserva (al principio solemos calcular de menos: de vez en cuando prueba en una máquina cuántas te quedaban de verdad). No hagas test de 1RM todavía.",
           "more": [("guia-umbral-de-carga-y-sobrecarga-progresiva.html", "Guía: sobrecarga progresiva"),
                    ("guia-rir-y-rpe-medir-el-esfuerzo.html", "Guía: RIR y RPE"),
                    ("guia-adaptaciones-neurales-y-fuerza.html", "Guía: por qué al principio subes tan rápido"),
                    ("rutina-push-pull-legs.html", "Siguiente paso: rutina Push Pull Legs"), ("rutina.html", "Crea tu rutina gratis")],
           "note": "Es una plantilla general para adultos sanos. Tu plan gratis de 7 días adapta ejercicios, series y cargas a tu objetivo, tu nivel y tus días, y el bot te explica la técnica de cada ejercicio."},
    "en": {"h": "Sample routine: 3-day full body", "ex": "Exercise", "sr": "Sets × reps",
           "days": [("Day A · Monday and Friday", [("Barbell back squat", "3 × 10-12", None), ("Bench press", "3 × 10-12", None),
                                                    ("Barbell row", "3 × 10-12", None), ("Plank", "3 × 20-30 s", None)]),
                    ("Day B · Wednesday", [("Deadlift", "3 × 8-10", None), ("Overhead press", "3 × 10-12", None),
                                           ("Lat pulldown", "3 × 10-12", None), ("Lunges", "2 × 10 per leg", None)]),
                    ],
           "alt": ("The following week", "Swap the order: Day B on Monday and Friday, Day A on Wednesday. Keep alternating A-B-A / B-A-B every week."),
           "plan_h": "Your first 8 weeks",
           "plan": [("Weeks 1-2", "2 sets × 12-15 with light weight: learn the technique of every exercise."),
                    ("Weeks 3-4", "2-3 sets per exercise; add a little weight when every set feels solid."),
                    ("Weeks 5-6", "3 sets × 10-12, as in the table."),
                    ("Weeks 7-8", "3 sets with a bit more load each week.")],
           "rules": "Train Monday, Wednesday and Friday: each muscle gets a new stimulus every 2 or 3 days, right when protein synthesis drops back down. Rest 1-2 minutes between sets and finish each set with 2 or 3 reps in reserve (beginners tend to underestimate this: now and then, check on a machine how many you really had left). Do not test your 1RM yet.",
           "more": [("push-pull-legs-routine.html", "Next step: Push Pull Legs routine"), ("how-much-protein-per-day.html", "How much protein per day"),
                    ("calculadoras.html", "Free macro and 1RM calculators"), ("rutina.html", "Free routine builder")],
           "note": "This is a general template for healthy adults. Your 7-day free plan adapts the exercises, sets and loads to your goal, level and schedule, and the bot explains the technique of every exercise."},
}


def beginner_html(L):
    t = BEG[L]
    celda = lambda x, u: ('<a href="%s">%s</a>' % (u, e(x))) if u else e(x)
    days = ""
    for name, rows in t["days"]:
        trs = "".join("<tr><td>%s</td><td>%s</td></tr>" % (celda(x, u), e(sr)) for x, sr, u in rows)
        days += f'<div class="c"><h3>{e(name)}</h3><table class="rt"><tr><th>{e(t["ex"])}</th><th>{e(t["sr"])}</th></tr>{trs}</table></div>'
    days += f'<div class="c"><h3>{e(t["alt"][0])}</h3><p>{e(t["alt"][1])}</p></div>'
    plan = "".join(f'<div class="c"><h3>{e(a)}</h3><p>{e(b)}</p></div>' for a, b in t["plan"])
    more = " · ".join(f'<a href="{u}">{e(n)}</a>' for u, n in t["more"])
    return (f'<section class="s" id="routine"><div class="w"><h2>{e(t["h"])}</h2><div class="g3">{days}</div>'
            f'<p style="margin-top:18px">{e(t["rules"])}</p></div></section>'
            f'<section class="s"><div class="w"><h2>{e(t["plan_h"])}</h2><div class="g4">{plan}</div>'
            f'<p class="note" style="margin-top:14px">{e(t["note"])}</p>'
            f'<div class="ctas" style="margin-top:18px"><a class="b g" href="start.html?lang={L}">🎁 {e(T[L]["trial"])}</a></div>'
            f'<p class="note more" style="margin-top:8px">{more}</p></div></section>')


PAGES += [
    {"file": "how-much-protein-per-day.html", "lang": "en", "pair": "guia-cuanta-proteina-y-cuando-tomarla.html", "no_creds": True, "body": PROTEIN_BODY,
     "title": "How Much Protein Per Day? Grams per Pound by Goal | DAZ Performance",
     "desc": "How much protein you need per day: 0.8 g/kg if sedentary, 1.6-2.2 g/kg (about 0.7-1 g per lb) to build muscle. Tables in pounds, how to split it and a free 7-day plan.",
     "kicker": "Nutrition · Protein", "h1": "How much protein per day do you really need?",
     "lead": "A sedentary adult needs about 0.8 grams of protein per kilo of body weight (0.36 g per pound). If you lift, aim for 1.6 to 2.2 grams per kilo, about 0.7 to 1 gram per pound, split into 4 or 5 meals of 20 to 40 grams. Here are the numbers for your goal and your weight in pounds.",
     "points": [("Your total matters most", "Daily protein and how you spread it count far more than which shake you use."),
                ("20 to 40 g per meal", "Four or five servings, roughly every 3 to 4 hours, real food first."),
                ("Your meal plan, free for 7 days", "Your free plan calculates your protein and macros and gives you meals in grams, every morning on Telegram.")],
     "faq": [("How much protein do I need per day to build muscle?", "1.6 to 2.2 grams per kilo of body weight per day, about 0.7 to 1 gram per pound, split into 4 or 5 servings of 20 to 40 grams."),
             ("How much protein per day if I don't work out?", "About 0.8 grams per kilo of body weight, roughly 0.36 grams per pound."),
             ("How much protein do I need to lose fat?", "In a calorie deficit, 1.6 to 2.4 grams per kilo helps preserve muscle. If you are overweight, calculate it from your goal weight, not your total weight."),
             ("How much protein can my body use in one meal?", "Muscle responds best to servings of about 0.25 to 0.5 grams per kilo, usually 20 to 40 grams, every three to four hours."),
             ("Is too much protein bad for your kidneys?", "In healthy people, amounts up to 2.2 grams per kilo have shown no risk to the liver or kidneys. Check with your doctor if you have a medical condition."),
             ("Do I need a protein shake right after training?", "No. The post-workout window lasts hours, not minutes. Have a protein serving within two hours before or after training."),
             ("What happens after the 7-day free trial?", "Nothing is charged automatically. If you like it, choose a pack. If not, you just stop getting the plan.")]},
    {"file": "rutina-gimnasio-principiantes.html", "lang": "es", "pair": "beginner-gym-routine.html", "beginner": True, "no_creds": True,
     "title": "Rutina de gimnasio para principiantes: cuerpo completo 3 días | DAZ Performance",
     "desc": "Rutina de gimnasio para principiantes gratis: cuerpo completo 3 días por semana con series y repeticiones, plan de 8 semanas y cómo progresar. Prueba tu plan 7 días gratis.",
     "kicker": "Principiantes · Gimnasio", "h1": "Rutina de gimnasio para principiantes: cuerpo completo 3 días",
     "lead": "Si empiezas en el gimnasio, lo mejor es entrenar 3 días por semana todo el cuerpo y aprender 5 movimientos básicos: sentadilla, bisagra de cadera, empuje, tirón y zancada. Aquí tienes la rutina completa de ejemplo, cómo hacerla las primeras 8 semanas y cómo subir el peso.",
     "points": [("El primer mes es para aprender", "Técnica y hábito primero. Al principio progresas rápido porque tu sistema nervioso aprende cada movimiento."),
                ("Empieza ligero y sube poco a poco", "Cuando todas las series te salgan bien en el máximo de repeticiones, sube un poco el peso la siguiente vez."),
                ("Hecha para ti, 7 días gratis", "Tu plan gratis adapta esta rutina a tu objetivo y tus días, y te explica la técnica de cada ejercicio en Telegram.")],
     "faq": [("¿Cuántos días debe entrenar un principiante?", "3 días por semana de cuerpo completo, por ejemplo lunes, miércoles y viernes. Así entrenas cada músculo cada 2 o 3 días y descansas entre sesiones."),
             ("¿Cuántas series y repeticiones hago al empezar?", "Las 2 primeras semanas, 2 series de 12 a 15 con poco peso. Después, hasta 3 series de 10 a 12 por ejercicio."),
             ("¿Cuándo subo el peso?", "Cuando completes todas las series en el máximo de repeticiones con buena técnica y 2 o 3 repeticiones de reserva, sube un poco la carga la siguiente sesión."),
             ("¿Tengo que entrenar hasta el fallo?", "No. Termina cada serie con 2 o 3 repeticiones de reserva. Al principio solemos calcular de menos cuántas nos quedan."),
             ("¿Debo hacer un test de mi máximo (1RM)?", "No si eres principiante: tu técnica con cargas máximas aún no es estable. Puedes estimarlo con nuestra calculadora gratis."),
             ("¿Qué pasa después de los 7 días gratis?", "No se cobra nada solo. Si te gusta, eliges un pack. Si no, dejas de recibir el plan.")]},
    {"file": "beginner-gym-routine.html", "lang": "en", "pair": "rutina-gimnasio-principiantes.html", "beginner": True, "no_creds": True,
     "title": "Beginner Gym Routine: Free 3-Day Full Body Workout Plan | DAZ Performance",
     "desc": "A free beginner gym routine: 3-day full body workout with sets and reps, your first 8 weeks and how to progress. Want it adapted to you? Try your plan free for 7 days.",
     "kicker": "Beginners · Gym", "h1": "Beginner gym routine: the 3-day full body plan",
     "lead": "If you are new to the gym, the best start is training your whole body 3 days a week and learning 5 basic movements: squat, hip hinge, push, pull and lunge. Here is the complete sample routine, how to run it for your first 8 weeks and when to add weight.",
     "points": [("Your first month is for learning", "Technique and habit first. You progress fast at the start because your nervous system is learning each movement."),
                ("Start light, add weight slowly", "When every set reaches the top of the rep range with good form, add a little weight next time."),
                ("Made for you, free for 7 days", "Your free plan adapts this routine to your goal and schedule, and explains the technique of every exercise on Telegram.")],
     "faq": [("How many days a week should a beginner work out?", "3 full-body days a week, for example Monday, Wednesday and Friday. Each muscle is trained every 2 or 3 days with rest in between."),
             ("How many sets and reps should a beginner do?", "For the first 2 weeks, 2 sets of 12 to 15 with light weight. Then build up to 3 sets of 10 to 12 per exercise."),
             ("When should I increase the weight?", "When you complete every set at the top of the rep range with good form and 2 or 3 reps in reserve, add a little load next session."),
             ("Should I train to failure?", "No. Finish each set with 2 or 3 reps in reserve. Beginners tend to underestimate how many reps they have left."),
             ("Should I test my one-rep max?", "Not as a beginner: your technique under maximal loads is not stable yet. You can estimate it with our free calculator."),
             ("What happens after the 7-day free trial?", "Nothing is charged automatically. If you like it, choose a pack. If not, you just stop getting the plan.")]},
]


def routine_html(L):
    t = PPL_T[L]
    days = ""
    for name, rows in PPL[L]:
        celda = lambda x, u: ('<a href="%s">%s</a>' % (u, e(x))) if u else e(x)
        trs = "".join("<tr><td>%s</td><td>%s</td></tr>" % (celda(x, u), e(sr)) for x, sr, u in rows)
        days += f'<div class="c"><h3>{e(name)}</h3><table class="rt"><tr><th>{e(t["ex"])}</th><th>{e(t["sr"])}</th></tr>{trs}</table></div>'
    more = " · ".join(f'<a href="{u}">{e(n)}</a>' for u, n in t["more"])
    return (f'<section class="s" id="routine"><div class="w"><h2>{e(t["h"])}</h2><div class="g3">{days}</div>'
            f'<h3 style="margin-top:26px">{e(t["week"])}</h3><p>{e(t["w3"])}</p><p>{e(t["w6"])}</p><p style="margin-top:10px">{e(t["rules"])}</p>'
            f'<p class="note" style="margin-top:14px">{e(t["note"])}</p>'
            f'<div class="ctas" style="margin-top:18px"><a class="b g" href="start.html?lang={L}">🎁 {e(T[L]["trial"])}</a></div>'
            f'<p class="note more" style="margin-top:8px">{more}</p></div></section>')


CSS = """*{box-sizing:border-box;margin:0;padding:0}body{width:100%;overflow-x:hidden;background:#0b0b0b;color:#fff;font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.w{width:100%;padding:0 clamp(16px,4vw,64px)}.hero{padding:clamp(40px,7vw,88px) 0;background:radial-gradient(1100px 480px at 80% -10%,rgba(212,175,55,.18),transparent 60%),linear-gradient(180deg,#12151c,#090b0f);border-bottom:1px solid rgba(255,255,255,.1)}
.k{display:inline-block;font-size:.78rem;font-weight:900;color:#d4af37;letter-spacing:1.6px;text-transform:uppercase;margin-bottom:12px}h1{font-size:clamp(2rem,4.2vw,3.3rem);font-weight:900;line-height:1.08;margin-bottom:16px;max-width:1000px}
h2{font-size:clamp(1.4rem,2.4vw,2.1rem);font-weight:900;margin-bottom:18px}h3{font-size:1.08rem;margin-bottom:6px}p{color:#a0aec0;line-height:1.65}.lead{font-size:1.12rem;max-width:860px;margin-bottom:24px}
.b{display:inline-flex;align-items:center;justify-content:center;font-weight:900;padding:15px 24px;border-radius:10px;text-decoration:none;border:1px solid transparent}.g{background:linear-gradient(135deg,#d4af37,#f3d266);color:#0b0b0b}.o{border-color:rgba(255,255,255,.18);color:#fff}
.ctas{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:12px}.note{font-size:.88rem;color:#cbd5e1}.s{padding:clamp(44px,6vw,80px) 0;border-bottom:1px solid rgba(255,255,255,.08)}
.g3{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}.g4{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}.g5{display:grid;grid-template-columns:repeat(5,1fr);gap:14px}.c{background:#12151c;border:1px solid rgba(255,255,255,.1);border-radius:16px;padding:22px}
.c.best{border-color:#d4af37;background:linear-gradient(180deg,#1a170b,#12151c 45%)}.pr{font-size:1.8rem;font-weight:900;margin:6px 0}.pr small{font-size:.85rem;color:#a0aec0}.c .b{width:100%;margin-top:14px}
.cred{display:flex;flex-wrap:wrap;gap:10px}.cred span{border:1px solid rgba(212,175,55,.4);border-radius:20px;padding:8px 14px;color:#f3d266;font-weight:700;font-size:.9rem}
details{background:#12151c;border:1px solid rgba(255,255,255,.1);border-radius:12px;padding:16px 18px;margin-bottom:12px}summary{cursor:pointer;font-weight:800}details p{margin-top:8px}
.n{width:38px;height:38px;border-radius:50%;display:grid;place-items:center;border:1px solid rgba(212,175,55,.4);color:#d4af37;font-weight:900;margin-bottom:12px}
.f{padding:30px clamp(16px,4vw,64px);font-size:.85rem;color:#718096}.f a{color:#cbd5e1}
table.rt{width:100%;border-collapse:collapse;margin-top:8px}.rt th,.rt td{text-align:left;padding:8px 6px;border-bottom:1px solid rgba(255,255,255,.08);color:#cbd5e1;font-size:.95rem}.rt th{color:#d4af37;font-size:.8rem;text-transform:uppercase;letter-spacing:.8px}.rt a,.more a{color:#f3d266}
@media(max-width:1100px){.g5{grid-template-columns:repeat(3,1fr)}.g4{grid-template-columns:repeat(2,1fr)}}@media(max-width:800px){.g3,.g4,.g5{grid-template-columns:1fr}}"""


# Déficit calórico (EE. UU., «calorie deficit»): todo sale del texto en inglés de las guías ya publicadas
# guia-perder-grasa-sin-perder-musculo.html y guia-calcular-calorias-metabolismo-basal-y-actividad.html;
# solo se añaden las libras (1 kg = 2,2046 lb) calculadas con esos mismos porcentajes.
DEFICIT_BODY = (
    '<section class="s" id="deficit"><div class="w"><h2>How big should your calorie deficit be?</h2>'
    '<p class="lead">A sensible starting point is a deficit of about 20 percent below your maintenance calories. Losing around 0.5 percent of your body weight per week preserves muscle and performance better than losing 1 percent or more.</p>'
    '<table class="rt"><tr><th>Body weight</th><th>0.5 % per week (ideal)</th><th>1 % per week (maximum)</th></tr>'
    '<tr><td>130 lb (59 kg)</td><td>about 0.65 lb (0.3 kg)</td><td>about 1.3 lb (0.6 kg)</td></tr>'
    '<tr><td>150 lb (68 kg)</td><td>about 0.75 lb (0.34 kg)</td><td>about 1.5 lb (0.68 kg)</td></tr>'
    '<tr><td>180 lb (82 kg)</td><td>about 0.9 lb (0.41 kg)</td><td>about 1.8 lb (0.82 kg)</td></tr>'
    '<tr><td>200 lb (91 kg)</td><td>about 1 lb (0.45 kg)</td><td>about 2 lb (0.91 kg)</td></tr>'
    '<tr><td>220 lb (100 kg)</td><td>about 1.1 lb (0.5 kg)</td><td>about 2.2 lb (1 kg)</td></tr></table>'
    '<p class="note" style="margin-top:14px">Very aggressive diets make the scale drop quickly in the first week, but much of it is water and glycogen. Then come more hunger, muscle loss, a lower resting burn and, often, rebound weight gain. Going slowly is, in the long run, the fastest route.</p>'
    '</div></section>'
    '<section class="s"><div class="w"><h2>How to calculate your deficit, step by step</h2><div class="g3">'
    '<div class="c"><h3>1. Your basal metabolism</h3><p>Mifflin-St Jeor usually fits today\'s population best. Men: 10 x weight (kg) + 6.25 x height (cm) - 5 x age + 5. Women: the same, but - 161 instead of + 5. Basal metabolism is about 60 percent of your daily burn.</p></div>'
    '<div class="c"><h3>2. Multiply by your activity</h3><p>Sedentary x 1.2 · light, 1-3 days x 1.375 · moderate, 3-5 days x 1.55 · high, 6-7 days x 1.725 · very high, two-a-days or a physical job x 1.9. That is your maintenance.</p></div>'
    '<div class="c"><h3>3. Subtract about 20 %</h3><p>Example: a 30-year-old man, 80 kg (176 lb) and 180 cm (5\'11"): 1,780 kcal basal x 1.55 = about 2,760 kcal to maintain; minus 20 percent leaves about 2,200 kcal a day to lose fat.</p></div>'
    '</div><p class="note" style="margin-top:14px">No formula is exact: they are based on population averages. Follow the plan for 2 to 3 weeks, review weight, measurements and how you feel, and adjust until you find your real number.</p>'
    '</div></section>'
    '<section class="s"><div class="w"><h2>Lose fat, not muscle</h2><div class="g3">'
    '<div class="c"><h3>High protein, heavy lifting</h3><p>Keep protein between 1.6 and 2.4 g per kilo (about 0.73 to 1.1 g per pound) and keep lifting heavy: it is the signal that tells your body the muscle is still needed.</p></div>'
    '<div class="c"><h3>Walk more</h3><p>Cardio helps raise output, and daily movement outside the gym, like walking, also counts a lot. Exercise creates a deficit without triggering as much hunger as cutting food all at once.</p></div>'
    '<div class="c"><h3>Feel less hungry</h3><p>Fill the plate with vegetables, fruit, legumes and lean meats to eat volume with fewer calories. Cut back on sauces, fried food, pastries and fatty cold cuts. Sleep well and plan your meals: what you cannot sustain does not work.</p></div>'
    '</div><p class="note" style="margin-top:14px">DAZ coach tip: if the scale stalls for two weeks in a row on the same plan, cut about 100 to 200 kcal or add about 2,000 daily steps, but change only one thing at a time. Weigh yourself 3 or 4 mornings a week under the same conditions and use the weekly average.</p>'
    '<div class="ctas" style="margin-top:18px"><a class="b g" href="start.html?lang=en">🎁 Get your fat-loss meal plan free for 7 days</a></div>'
    '<p class="note more" style="margin-top:8px"><a href="guia-perder-grasa-sin-perder-musculo.html?lang=en">Full guide: losing fat without losing muscle</a> · '
    '<a href="guia-calcular-calorias-metabolismo-basal-y-actividad.html?lang=en">Full guide: how to calculate your calories</a> · <a href="calculadoras.html">Free calorie and macro calculator</a> · <a href="how-much-protein-per-day.html">How much protein per day</a></p>'
    '</div></section>')

# Cafeína antes de entrenar (EE. UU., «pre-workout caffeine»): todo sale del texto en inglés de la guía ya publicada
# guia-cafeina.html; solo se añaden las libras y los ejemplos con esos mismos rangos (3-6 mg/kg, tope 400 mg/día).
CAFFEINE_BODY = (
    '<section class="s" id="caffeine"><div class="w"><h2>Caffeine before a workout: dose and timing</h2>'
    '<table class="rt"><tr><th>Use</th><th>Dose</th><th>Timing</th><th>Evidence</th></tr>'
    '<tr><td>Strength and power</td><td>3-6 mg/kg (about 1.4-2.7 mg/lb)</td><td>60 min before</td><td>A</td></tr>'
    '<tr><td>Endurance</td><td>3-6 mg/kg or 100-300 mg during</td><td>Before or at 15-80 min</td><td>A</td></tr>'
    '<tr><td>Focus</td><td>1-3 mg/kg</td><td>30-60 min before</td><td>A</td></tr>'
    '<tr><td>Limit</td><td>No more than 9 mg/kg or 400 mg/day routinely</td><td>-</td><td>-</td></tr></table>'
    '<h3 style="margin-top:26px">Examples in pounds (strength training)</h3>'
    '<table class="rt"><tr><th>Body weight</th><th>Start here (3 mg/kg)</th><th>Upper end (6 mg/kg, never above 400 mg/day)</th></tr>'
    '<tr><td>130 lb (59 kg)</td><td>about 180 mg</td><td>about 350 mg</td></tr>'
    '<tr><td>150 lb (68 kg)</td><td>about 200 mg</td><td>400 mg</td></tr>'
    '<tr><td>180 lb (82 kg)</td><td>about 245 mg</td><td>400 mg</td></tr>'
    '<tr><td>200 lb (91 kg)</td><td>about 270 mg</td><td>400 mg</td></tr></table>'
    '<p class="note" style="margin-top:14px">Always start at the low end of the range and see how your body reacts before increasing it. One cup of coffee may contain 60 to 150 milligrams, so check the label of your pre-workout for the exact amount.</p>'
    '</div></section>'
    '<section class="s"><div class="w"><h2>What you need to know</h2><div class="g3">'
    '<div class="c"><h3>How it works</h3><p>Caffeine blocks adenosine receptors, a molecule that builds up in the brain and makes you feel tired. You feel more alert and focused, and effort feels easier. It peaks in the blood 30 to 60 minutes after intake and its effects can last between two and a half and ten hours.</p></div>'
    '<div class="c"><h3>Side effects and sleep</h3><p>The most common are jitters, a racing heart, stomach upset, anxiety and insomnia. If you train in the evening, late caffeine can wreck your sleep, and poor sleep costs far more performance than caffeine gives. Avoid it 6 to 8 hours before bed.</p></div>'
    '<div class="c"><h3>Tolerance</h3><p>If you consume a lot of caffeine daily, its training effect shrinks. Save the higher dose for your most important sessions or competitions and keep intake moderate on other days. Regular coffee works just as well as pills.</p></div>'
    '</div><p class="note" style="margin-top:14px">Check with your doctor before using it if you have a medical condition, are pregnant or take medication.</p>'
    '<div class="ctas" style="margin-top:18px"><a class="b g" href="start.html?lang=en">🎁 Get your supplement plan free for 7 days</a></div>'
    '<p class="note more" style="margin-top:8px"><a href="guia-cafeina.html?lang=en">Full guide: caffeine, the most evidence-backed stimulant</a> · '
    '<a href="creatine-dosage.html">Creatine dosage</a> · <a href="how-much-protein-per-day.html">How much protein per day</a> · <a href="calculadoras.html">Free macro and 1RM calculators</a></p>'
    '</div></section>')

PAGES += [
    {"file": "calorie-deficit-to-lose-fat.html", "lang": "en", "pair": "guia-perder-grasa-sin-perder-musculo.html", "no_creds": True, "body": DEFICIT_BODY,
     "title": "Calorie Deficit to Lose Fat: How Much & How to Calculate It",
     "desc": "How big a calorie deficit should be: about 20% below maintenance, losing 0.5% of your weight per week. Step-by-step calculation, examples in pounds and a free 7-day plan.",
     "kicker": "Nutrition · Fat loss", "h1": "Calorie deficit to lose fat: how much, and how to calculate it",
     "lead": "To lose fat you must burn more energy than you take in. Start with a deficit of about 20 percent below your maintenance calories and aim to lose around 0.5 percent of your body weight per week: about 0.9 lb a week at 180 lb. Here is how to calculate it and how to keep your muscle.",
     "points": [("About 20 % below maintenance", "A moderate deficit you can keep beats a crash diet that ends in rebound."),
                ("0.5 % of your weight per week", "Slow enough to keep muscle and performance; 1 % is the maximum."),
                ("Your meal plan, free for 7 days", "Your free plan sets your calories and a menu in grams, every morning on Telegram.")],
     "faq": [("How big should my calorie deficit be?", "A sensible starting point is about 20 percent below your maintenance calories, aiming to lose around 0.5 percent of your body weight per week. 1 percent per week is the maximum."),
             ("How do I calculate my maintenance calories?", "Estimate your basal metabolism with a formula such as Mifflin-St Jeor and multiply it by your activity factor (1.2 sedentary up to 1.9 very high). Then follow it for 2 to 3 weeks and adjust with your real results."),
             ("How much weight should I lose per week?", "About 0.5 percent of your body weight: roughly 0.75 lb a week at 150 lb or 0.9 lb at 180 lb. Faster losses are often water and glycogen, and cost more muscle."),
             ("How do I lose fat without losing muscle?", "Keep protein between 1.6 and 2.4 g per kilo (about 0.73 to 1.1 g per pound), keep lifting heavy and avoid very aggressive deficits."),
             ("What if the scale stops moving?", "If it stalls for two weeks in a row on the same plan, cut about 100 to 200 kcal or add about 2,000 daily steps, changing only one thing at a time."),
             ("What happens after the 7-day free trial?", "Nothing is charged automatically. If you like it, choose a pack. If not, you just stop getting the plan.")]},
    {"file": "pre-workout-caffeine.html", "lang": "en", "pair": "guia-cafeina.html", "no_creds": True, "body": CAFFEINE_BODY,
     "title": "Pre-Workout Caffeine: How Much & When to Take It",
     "desc": "Pre-workout caffeine dose: 3-6 mg per kg (about 1.4-2.7 mg per lb) about 60 minutes before training, never above 400 mg a day. Examples in pounds, side effects and a free plan.",
     "kicker": "Supplements · Caffeine", "h1": "Pre-workout caffeine: how much and when to take it",
     "lead": "The best-supported dose is 3 to 6 milligrams of caffeine per kilo of body weight (about 1.4 to 2.7 mg per pound), taken about 60 minutes before training. Start at the low end, keep it under 400 mg a day and avoid it 6 to 8 hours before bed.",
     "points": [("3-6 mg per kilo", "About 200 to 400 mg for a 150 lb adult; lower doses of 100 to 300 mg also help."),
                ("About 60 minutes before", "It peaks in the blood 30 to 60 minutes after you take it."),
                ("Your supplements, free for 7 days", "Your free plan includes your supplements with doses and timing, every morning on Telegram.")],
     "faq": [("How much caffeine should I take before a workout?", "3 to 6 mg per kilo of body weight (about 1.4 to 2.7 mg per pound). For a 70 kilo (154 lb) person that is 210 to 420 mg; always start at the low end and stay under about 400 mg a day."),
             ("When should I take caffeine before training?", "About 60 minutes before. It peaks in the blood 30 to 60 minutes after intake."),
             ("Is more caffeine better?", "No. Above 9 mg per kilo there is no extra benefit and side effects rise sharply."),
             ("Can I train in the evening with caffeine?", "Avoid it 6 to 8 hours before bed: poor sleep costs far more performance than caffeine gives."),
             ("Is coffee as good as a pre-workout?", "Regular coffee works just as well as pills; it is just harder to know the exact dose, since one cup may contain 60 to 150 mg."),
             ("What happens after the 7-day free trial?", "Nothing is charged automatically. If you like it, choose a pack. If not, you just stop getting the plan.")]},
]

# Sobrecarga progresiva (EE. UU., «progressive overload»; acción 1 del informe del director, la mejor cubría 0 %):
# todo sale del texto en inglés de las guías ya publicadas guia-sobrecarga-progresiva-y-doble-progresion.html y
# guia-umbral-de-carga-y-sobrecarga-progresiva.html; solo se añaden las libras (12 kg = 26,5 lb; 14 kg = 30,9 lb).
OVERLOAD_BODY = (
    '<section class="s" id="overload"><div class="w"><h2>What progressive overload means</h2>'
    '<p class="lead">For your body to improve, the stimulus has to exceed a minimum threshold without going past the maximum you can tolerate. Progressive overload means moving that bar up as you adapt: what is optimal today will only maintain you a few months from now.</p>'
    '<table class="rt"><tr><th>Load type</th><th>Effect</th></tr>'
    '<tr><td>No effect</td><td>Below threshold, nothing changes</td></tr>'
    '<tr><td>Maintenance</td><td>Keeps your level</td></tr>'
    '<tr><td>Optimal</td><td>Improves performance</td></tr>'
    '<tr><td>Excessive</td><td>If repeated, performance declines</td></tr></table>'
    '</div></section>'
    '<section class="s"><div class="w"><h2>Four ways to progress</h2><div class="g4">'
    '<div class="c"><h3>More weight</h3><p>Raise intensity. On squats, deadlifts or bench press it is realistic to add a few kilos per mesocycle for quite a long time.</p></div>'
    '<div class="c"><h3>More volume</h3><p>More reps, sets or exercises. Do not exceed about 8 to 10 sets per muscle per session; if you need more, increase frequency.</p></div>'
    '<div class="c"><h3>More frequency</h3><p>Train the muscle on more days, which also lets you spread the volume better.</p></div>'
    '<div class="c"><h3>More time under tension</h3><p>Make each rep longer. If you lack small plates, add one rep or one second of controlled lowering.</p></div>'
    '</div><p class="note" style="margin-top:14px">Ideally, change one variable at a time in small steps, so you can see what works for you and avoid exceeding your recovery capacity. Cutting rest (density) tends to raise fatigue and reduce the force you produce in each set, so it is not the best route for muscle growth.</p>'
    '</div></section>'
    '<section class="s"><div class="w"><h2>Compound lifts: load progression</h2>'
    '<p>Choose a weight you can lift for 3 sets of 8 reps without reaching failure, and in the following weeks raise the weight a little while dropping one or two reps. Another option is to keep the weight and add reps up to a target before increasing it.</p>'
    '<h2 style="margin-top:30px">Isolation work: double progression</h2>'
    '<p>On exercises like biceps curls or lateral raises you cannot add weight every week. Choose a range, for example 12 to 15 reps, and a weight you can lift for 3 sets of 12. Each session try to add reps until you reach 3 sets of 15. Then raise the weight by the smallest available increment, go back to 3 sets of 12 and repeat.</p>'
    '<table class="rt"><tr><th>Week</th><th>Weight</th><th>Set 1</th><th>Set 2</th><th>Set 3</th></tr>'
    '<tr><td>1</td><td>12 kg (about 26 lb)</td><td>12</td><td>12</td><td>12</td></tr>'
    '<tr><td>2</td><td>12 kg (about 26 lb)</td><td>14</td><td>13</td><td>12</td></tr>'
    '<tr><td>3</td><td>12 kg (about 26 lb)</td><td>15</td><td>14</td><td>14</td></tr>'
    '<tr><td>4</td><td>12 kg (about 26 lb)</td><td>15</td><td>15</td><td>15</td></tr>'
    '<tr><td>5</td><td>14 kg (about 31 lb)</td><td>12</td><td>12</td><td>12</td></tr></table>'
    '<p class="note" style="margin-top:14px">DAZ coach tip: log weights and reps every session. If you have not improved at all in three or four weeks, the stimulus no longer beats your threshold and it is time to change one variable.</p>'
    '<div class="ctas" style="margin-top:18px"><a class="b g" href="start.html?lang=en">🎁 Get a workout that progresses for you, free for 7 days</a></div>'
    '<p class="note more" style="margin-top:8px"><a href="guia-sobrecarga-progresiva-y-doble-progresion.html?lang=en">Full guide: progressive overload and double progression</a> · '
    '<a href="guia-umbral-de-carga-y-sobrecarga-progresiva.html?lang=en">Full guide: training threshold</a> · <a href="how-many-sets-per-muscle-per-week.html">How many sets per muscle per week</a> · <a href="rutina.html">Free routine builder</a></p>'
    '</div></section>')

# Series por músculo y semana (EE. UU., «how many sets per muscle per week»; acción 2 del informe del director, 20 %):
# todo sale del texto en inglés y de la tabla de la guía ya publicada guia-volumen-para-hipertrofia-mev-mav-mrv.html.
SETS_ROWS = [("Chest", "4-6", "8", "12-20", "22+"), ("Back", "6-8", "10", "14-22", "25+"),
             ("Side and rear delts", "0-6", "8", "16-22", "26+"), ("Biceps", "4-6", "8", "14-20", "26+"),
             ("Triceps", "4-6", "6", "10-14", "18+"), ("Quads", "6", "8", "12-18", "20+"),
             ("Hamstrings", "3-4", "6", "10-16", "20+"), ("Glutes", "0-4", "4", "8-12", "16+"), ("Calves", "6", "8", "12-16", "20+")]
SETS_BODY = (
    '<section class="s" id="sets"><div class="w"><h2>Weekly sets per muscle group</h2>'
    '<p class="lead">Approximate ranges of hard sets per week. MEV is the least you can do and still progress; MAV is the sweet spot; MRV is the most you can recover from.</p>'
    '<div style="overflow-x:auto"><table class="rt"><tr><th>Muscle group</th><th>Maintenance</th><th>MEV</th><th>MAV</th><th>MRV</th></tr>'
    + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td><td>{x}</td></tr>" for a, b, c, d, x in SETS_ROWS) +
    '</table></div></div></section>'
    '<section class="s"><div class="w"><h2>The four volume landmarks</h2><div class="g4">'
    '<div class="c"><h3>MV</h3><p>Maintenance volume: the minimum to avoid losing muscle.</p></div>'
    '<div class="c"><h3>MEV</h3><p>Minimum effective volume: the least you can do and still progress.</p></div>'
    '<div class="c"><h3>MAV</h3><p>Maximum adaptive volume: the best ratio of effort to results.</p></div>'
    '<div class="c"><h3>MRV</h3><p>Maximum recoverable volume: above it, gains stall or even reverse.</p></div>'
    '</div><p class="note" style="margin-top:14px">A good mesocycle starts near MEV and moves toward MRV, only touching it at the end.</p></div></section>'
    '<section class="s"><div class="w"><h2>How to find your number</h2><div class="g3">'
    '<div class="c"><h3>Start at about 10 sets</h3><p>Start with a moderate volume, for example 10 weekly sets per muscle group, and increase it progressively each week.</p></div>'
    '<div class="c"><h3>8 to 10 per session, max</h3><p>Beyond about 8 to 10 hard sets per muscle in one session, quality drops. If you need more volume, spread it over more days.</p></div>'
    '<div class="c"><h3>Count compound lifts</h3><p>A squat counts for quads and glutes, and a bench press also stimulates triceps and front delts. Cover about half of a muscle\'s volume with direct exercises and half with compound lifts.</p></div>'
    '</div><p class="note" style="margin-top:14px">When performance stops rising, effort spikes or you are not recovered for the next session, you are approaching your MRV. Poor sleep, eating below your needs, a physically demanding job and stress lower it; experience, good diet and rest raise it. That is why copying a pro bodybuilder\'s routine rarely works.</p>'
    '<div class="ctas" style="margin-top:18px"><a class="b g" href="start.html?lang=en">🎁 Get your weekly sets planned for you, free for 7 days</a></div>'
    '<p class="note more" style="margin-top:8px"><a href="guia-volumen-para-hipertrofia-mev-mav-mrv.html?lang=en">Full guide: MEV, MAV and MRV</a> · '
    '<a href="progressive-overload.html">Progressive overload</a> · <a href="push-pull-legs-routine.html">Push Pull Legs routine</a> · <a href="rutina.html">Free routine builder</a></p>'
    '</div></section>')

PAGES += [
    {"file": "progressive-overload.html", "lang": "en", "pair": "guia-sobrecarga-progresiva-y-doble-progresion.html", "no_creds": True, "body": OVERLOAD_BODY,
     "title": "Progressive Overload: 4 Ways to Keep Building Muscle",
     "desc": "Progressive overload explained: add weight, volume, frequency or time under tension, one variable at a time. Double progression example in pounds and a free 7-day plan.",
     "kicker": "Training · Progression", "h1": "Progressive overload: how to keep getting stronger every month",
     "lead": "If you always repeat the same load, its effect keeps shrinking. Progressive overload means raising the stimulus as you adapt: more weight, more volume, more frequency or more time under tension, one small step at a time.",
     "points": [("One variable at a time", "Small steps show you what works and keep you inside your recovery capacity."),
                ("Double progression", "On curls or lateral raises, add reps first, then the smallest weight jump."),
                ("Your plan, free for 7 days", "Your free plan sets the weights and reps for each session, every morning on Telegram.")],
     "faq": [("What is progressive overload?", "Raising the training stimulus as you adapt, so it keeps exceeding your threshold: more weight, more reps or sets, more training days or longer reps."),
             ("How do I apply progressive overload on compound lifts?", "Choose a weight you can lift for 3 sets of 8 without failure, then raise the weight a little while dropping one or two reps, or keep the weight and add reps up to a target before increasing it."),
             ("What is double progression?", "Pick a range such as 12 to 15 reps. Add reps each session until you reach 3 sets of 15, then raise the weight by the smallest increment and go back to 3 sets of 12."),
             ("What if I have no small plates?", "Progress by adding one rep or one second of controlled lowering. Small steady gains beat big jumps."),
             ("When should I change my program?", "If you have not improved at all in three or four weeks, the stimulus no longer beats your threshold: change one variable."),
             ("What happens after the 7-day free trial?", "Nothing is charged automatically. If you like it, choose a pack. If not, you just stop getting the plan.")]},
    {"file": "how-many-sets-per-muscle-per-week.html", "lang": "en", "pair": "guia-volumen-para-hipertrofia-mev-mav-mrv.html", "no_creds": True, "body": SETS_BODY,
     "title": "How Many Sets per Muscle per Week? MEV, MAV & MRV Chart",
     "desc": "How many sets per muscle per week to build muscle: weekly ranges for chest, back, delts, arms and legs (MEV, MAV, MRV), the 8-10 sets per session limit and a free 7-day plan.",
     "kicker": "Training · Volume", "h1": "How many sets per muscle per week to build muscle",
     "lead": "Volume is the variable with the biggest impact on muscle growth. In the chart below, the productive weekly range (MAV) goes from 8-12 sets for glutes to 16-22 for side and rear delts, and each person has their own range between the minimum that works and the maximum they can recover from.",
     "points": [("Start around 10 sets", "Then add sets week by week while you keep recovering."),
                ("No more than 8-10 per session", "Need more? Spread it over more training days."),
                ("Your sets, free for 7 days", "Your free plan sets the weekly volume for each muscle, every morning on Telegram.")],
     "faq": [("How many sets per muscle per week should I do?", "A moderate start is about 10 weekly sets per muscle group, increased progressively. The productive range (MAV) is roughly 12-20 for chest, 14-22 for back and 12-18 for quads."),
             ("How many sets per muscle in one workout?", "Beyond about 8 to 10 hard sets for one muscle group in a session, quality drops and the rest adds little. Spread extra volume over more days."),
             ("Do compound exercises count toward my sets?", "Yes. A squat counts for quads and glutes, and a bench press also stimulates triceps and front delts. Cover about half of a muscle's volume with direct exercises and half with compound lifts."),
             ("How do I know I am doing too much?", "When performance stops rising, effort spikes or you are not recovered for the next session, you are near your maximum recoverable volume (MRV)."),
             ("What happens after the 7-day free trial?", "Nothing is charged automatically. If you like it, choose a pack. If not, you just stop getting the plan.")]},
]


# Cómo ganar músculo (EE. UU., «how to build muscle»; acción 3 del informe del director, la mejor cubría 50 %):
# todo sale del texto en inglés de las guías ya publicadas guia-como-crece-el-musculo-hipertrofia.html y
# guia-ganar-masa-muscular-superavit-limpio.html; solo se añaden las libras (75 kg = 165 lb; 0,2-0,4 kg = 0,4-0,9 lb;
# 1,6-2,2 g/kg = 0,7-1 g/lb; 4-5 g/kg = 1,8-2,3 g/lb).
BUILD_BODY = (
    '<section class="s" id="build"><div class="w"><h2>How muscle actually grows</h2>'
    '<p class="lead">Muscle proteins are constantly being built and broken down. If synthesis beats breakdown, you gain mass; if they match, you maintain it; if breakdown wins, you lose it. Lifting weights and eating enough protein tip the balance toward synthesis after each session.</p>'
    '<p>Current evidence suggests mechanical tension is the main driver of muscle growth, while muscle damage and metabolic stress are more likely consequences of that tension than independent causes. That is why each set has to be truly challenging, with good form.</p>'
    '</div></section>'
    '<section class="s"><div class="w"><h2>Step 1 · Train for growth</h2>'
    '<div style="overflow-x:auto"><table class="rt"><tr><th>Variable</th><th>Recommendation</th></tr>'
    '<tr><td>Intensity</td><td>60-80% of 1RM</td></tr>'
    '<tr><td>Reps</td><td>6-12</td></tr>'
    '<tr><td>Sets per muscle per session</td><td>3-5</td></tr>'
    '<tr><td>Rest</td><td>1-2 min (3 min on heavy compound lifts)</td></tr>'
    '<tr><td>Frequency</td><td>Twice a week per muscle</td></tr>'
    '<tr><td>Eccentric</td><td>Controlled, about 2 s</td></tr></table></div>'
    '<p class="note" style="margin-top:14px">The relationship between volume and growth is an inverted U: at first more work brings more results, but past a certain point the response plateaus or even drops because fatigue outweighs your ability to recover. Allow about 48 hours before loading the same muscle hard again and increase volume gradually.</p>'
    '</div></section>'
    '<section class="s"><div class="w"><h2>Step 2 · Eat a lean surplus</h2><div class="g4">'
    '<div class="c"><h3>+300 to 500 kcal a day</h3><p>In a study in athletes, eating about 740 extra kcal a day instead of 390 gave similar lean mass gains but 15 to 20 percent more fat. Overeating does not speed up muscle growth; it just adds fat.</p></div>'
    '<div class="c"><h3>Protein 1.6-2.2 g/kg</h3><p>About 0.7 to 1 g per pound of body weight. Going higher rarely adds anything.</p></div>'
    '<div class="c"><h3>Carbs 4-5 g/kg or more</h3><p>About 1.8 to 2.3 g per pound. They fuel hard sessions and support recovery.</p></div>'
    '<div class="c"><h3>Fat 20-30% of calories</h3><p>If reaching your calories is hard, use dense foods: nuts, olive oil, oats, rice and homemade shakes.</p></div>'
    '</div></div></section>'
    '<section class="s"><div class="w"><h2>Example: a 165 lb (75 kg) man, maintenance 2,700 kcal</h2>'
    '<div style="overflow-x:auto"><table class="rt"><tr><th>Item</th><th>Amount</th><th>Calculation</th></tr>'
    '<tr><td>Target calories</td><td>3,100 kcal</td><td>2,700 + 400</td></tr>'
    '<tr><td>Protein</td><td>150 g (600 kcal)</td><td>2 g x 75 kg</td></tr>'
    '<tr><td>Fat</td><td>85 g (765 kcal)</td><td>about 25% of kcal</td></tr>'
    '<tr><td>Carbs</td><td>435 g (1,735 kcal)</td><td>remaining kcal / 4</td></tr>'
    '<tr><td>Expected weekly gain</td><td>0.4-0.9 lb (0.2-0.4 kg)</td><td>0.25-0.5% of body weight</td></tr></table></div>'
    '</div></section>'
    '<section class="s"><div class="w"><h2>Step 3 · Check you are on track</h2>'
    '<p>A reasonable gain is usually 0.25 to 0.5 percent of body weight per week, closer to the top if you are a beginner. If you gain much faster, you are probably adding extra fat: cut about 150 kcal. If your weight does not move in two or three weeks, add the same amount. Besides the scale, track your waist, photos and strength progress. If your waist grows much faster than your arms or chest, it is time to adjust.</p>'
    '<p class="note" style="margin-top:14px">DAZ coach tip: if eating that much is hard, add a homemade shake with milk, oats, banana and peanut butter: about 700 easy-to-drink kcal.</p>'
    '<div class="ctas" style="margin-top:18px"><a class="b g" href="start.html?lang=en">🎁 Get your muscle-building plan free for 7 days</a></div>'
    '<p class="note more" style="margin-top:8px"><a href="guia-como-crece-el-musculo-hipertrofia.html?lang=en">Full guide: how muscle grows</a> · '
    '<a href="guia-ganar-masa-muscular-superavit-limpio.html?lang=en">Full guide: building muscle with a lean surplus</a> · <a href="how-many-sets-per-muscle-per-week.html">How many sets per muscle per week</a> · '
    '<a href="progressive-overload.html">Progressive overload</a> · <a href="how-much-protein-per-day.html">How much protein per day</a> · <a href="rutina.html">Free routine builder</a></p>'
    '</div></section>')

PAGES += [
    {"file": "how-to-build-muscle.html", "lang": "en", "pair": "guia-ganar-masa-muscular-superavit-limpio.html", "no_creds": True, "body": BUILD_BODY,
     "title": "How to Build Muscle: Training, Calories & Protein Guide",
     "desc": "How to build muscle in 3 steps: hard sets of 6-12 reps, a 300-500 kcal surplus with 0.7-1 g of protein per lb, and weekly checks. Free 7-day plan.",
     "kicker": "Training · Muscle gain", "h1": "How to build muscle: train hard, eat a little more, check every week",
     "lead": "Muscle grows when protein synthesis outpaces breakdown over weeks. Mechanical tension from hard sets is the main trigger, and a moderate calorie surplus with enough protein turns it into new muscle with little fat.",
     "points": [("Tension first", "3-5 hard sets of 6-12 reps per muscle, twice a week, with a controlled lowering."),
                ("A lean surplus", "300-500 extra kcal a day is enough. Eating more only adds fat."),
                ("Your plan, free for 7 days", "Your free plan sets your workout and meals in grams, every morning on Telegram.")],
     "faq": [("How do I start building muscle?", "Lift at about 60-80% of your 1RM for 6-12 reps, 3-5 sets per muscle per session, twice a week, and eat 300-500 kcal above maintenance with 1.6-2.2 g of protein per kilo."),
             ("How many calories do I need to build muscle?", "A surplus of 300 to 500 kcal a day over maintenance. In a study in athletes, eating about 740 extra kcal instead of 390 gave similar lean mass gains but more fat."),
             ("How much protein do I need to build muscle?", "Between 1.6 and 2.2 g per kilo of body weight, about 0.7 to 1 g per pound. Going higher rarely adds anything."),
             ("How fast can I build muscle?", "A reasonable gain is 0.25 to 0.5 percent of body weight per week, closer to the top if you are a beginner. Faster usually means extra fat."),
             ("How often should I train each muscle?", "About twice a week, allowing around 48 hours before loading the same muscle hard again."),
             ("What happens after the 7-day free trial?", "Nothing is charged automatically. If you like it, choose a pack. If not, you just stop getting the plan.")]},
]



# Suplementos con evidencia (EE. UU., «evidence based supplements»; el motor de landings la marcaba pendiente con cobertura 0 %):
# todo sale del texto en inglés de las guías ya publicadas guia-ayudas-ergogenicas-suplementos-con-evidencia.html,
# guia-bcaa-y-eaa.html y guia-citrulina-y-nitratos.html; no se añade ningún dato nuevo. Lleva al Pack Suplementos (enlace de Stripe existente).
SUPP_BODY = (
    '<section class="s" id="groups"><div class="w"><h2>How supplements are graded</h2>'
    '<p class="lead">The Australian Institute of Sport sorts supplements into four groups. Only group A has strong evidence; the rest are promising, unproven or risky.</p><div class="g4">'
    '<div class="c"><h3>Group A · Strong evidence</h3><p>Sports foods (drinks, gels, protein powder), medical supplements such as iron or vitamin D when there is a deficiency, and performance supplements: caffeine, creatine, beta-alanine, bicarbonate and nitrates.</p></div>'
    '<div class="c"><h3>Group B · Promising</h3><p>Promising but insufficient evidence.</p></div>'
    '<div class="c"><h3>Group C · Little or none</h3><p>Little or no evidence behind them.</p></div>'
    '<div class="c"><h3>Group D · Avoid</h3><p>Banned substances or products at risk of contamination that could cause a failed drug test.</p></div>'
    '</div></div></section>'
    '<section class="s"><div class="w"><h2>Evidence-based supplements and guide doses</h2>'
    '<div style="overflow-x:auto"><table class="rt"><tr><th>Supplement</th><th>Dose</th><th>When</th><th>What for</th></tr>'
    '<tr><td>Creatine monohydrate</td><td>3-5 g/day</td><td>Any time, daily</td><td>Strength, power, muscle</td></tr>'
    '<tr><td>Caffeine</td><td>3-6 mg/kg</td><td>60 min before</td><td>Strength, endurance, focus</td></tr>'
    '<tr><td>Beta-alanine</td><td>3-6.4 g/day split</td><td>Daily for weeks</td><td>Efforts of 30 s-10 min</td></tr>'
    '<tr><td>Sodium bicarbonate</td><td>0.2-0.3 g/kg</td><td>60-150 min before with water</td><td>Very intense short efforts</td></tr>'
    '<tr><td>Protein powder</td><td>20-40 g</td><td>When food falls short</td><td>Top up daily protein</td></tr>'
    '<tr><td>Omega 3 (EPA+DHA)</td><td>1-2 g/day</td><td>With meals</td><td>General health</td></tr>'
    '<tr><td>Vitamin D</td><td>Based on blood test</td><td>With a fatty meal</td><td>Fix deficiency</td></tr></table></div>'
    '</div></section>'
    '<section class="s"><div class="w"><h2>The four worth knowing</h2><div class="g4">'
    '<div class="c"><h3>Creatine</h3><p>The most studied supplement for strength, power and muscle mass. 3 to 5 g a day at any time is enough; stores saturate within a few weeks, with no loading phase or sugar needed.</p></div>'
    '<div class="c"><h3>Caffeine</h3><p>Improves strength, endurance and focus at 3 to 6 mg per kilo an hour before. 1 to 3 mg per kilo already helps with fatigue; above 6 mg per kilo jitters and poor sleep increase. Start low and avoid it in the afternoon.</p></div>'
    '<div class="c"><h3>Beta-alanine</h3><p>Buffers acidity in intense efforts of 30 seconds to 10 minutes: long sets of 15+ reps, circuits, combat sports. Not for max lifts. Split the daily dose to reduce the harmless tingling.</p></div>'
    '<div class="c"><h3>Nitrates (beetroot)</h3><p>5 to 13 mmol, roughly 300 to 500 ml of beetroot juice or 70 to 140 ml of concentrate, 2 to 3 hours before. Clearest effect in endurance efforts of 4 to 30 minutes and repeated sprints.</p></div>'
    '</div></div></section>'
    '<section class="s"><div class="w"><h2>What you do not need</h2>'
    '<p>If you eat enough protein, BCAAs offer no extra benefit: a meal or a complete protein shake is a better choice. Glutamine has hospital uses but has not been shown to build muscle in healthy people. Citrulline malate has mixed research. Many pre-workouts are expensive and mostly provide caffeine with small doses of other ingredients. Before buying anything, review your diet, sleep and training, and choose products with a quality seal if you compete under drug testing.</p>'
    '<p class="note" style="margin-top:14px">DAZ coach tip: if you buy only one supplement, make it creatine monohydrate; it is cheap, safe and has the most evidence for anyone who lifts. Check with your doctor before using any supplement if you have a medical condition, are pregnant or take medication.</p>'
    '<div class="ctas" style="margin-top:18px"><a class="b g" href="start.html?lang=en">🎁 Get your supplement plan free for 7 days</a>'
    '<a class="b o" href="' + PAY["sup"] + '" target="_blank" rel="noopener">💊 Supplements Pack · €1.99/mo</a></div>'
    '<p class="note more" style="margin-top:8px"><a href="guia-ayudas-ergogenicas-suplementos-con-evidencia.html?lang=en">Full guide: evidence-based supplements</a> · '
    '<a href="creatine-dosage.html">Creatine dosage</a> · <a href="pre-workout-caffeine.html">Pre-workout caffeine</a> · '
    '<a href="guia-bcaa-y-eaa.html?lang=en">BCAA vs EAA</a> · <a href="guia-citrulina-y-nitratos.html?lang=en">Citrulline and nitrates</a> · <a href="how-much-protein-per-day.html">How much protein per day</a></p>'
    '</div></section>')

PAGES += [
    {"file": "evidence-based-supplements.html", "lang": "en", "pair": "guia-ayudas-ergogenicas-suplementos-con-evidencia.html", "no_creds": True, "body": SUPP_BODY,
     "title": "Evidence-Based Supplements: What Works & Doses (AIS Group A)",
     "desc": "Evidence-based supplements for lifting: creatine 3-5 g/day, caffeine 3-6 mg/kg, beta-alanine, bicarbonate, nitrates and protein, with doses, timing and what to skip. Free 7-day plan.",
     "kicker": "Nutrition · Supplements", "h1": "Evidence-based supplements: what actually works and how much to take",
     "lead": "Only a handful of supplements have strong evidence: creatine, caffeine, beta-alanine, bicarbonate, nitrates and sports foods like protein powder. Here are their guide doses and timing, and what you can skip.",
     "points": [("Group A only", "We follow the Australian Institute of Sport classification: strong evidence first."),
                ("Doses and timing", "How much, when and what each one is for, in one chart."),
                ("Your stack, free for 7 days", "Your free plan sets your supplements with doses and timing, every morning on Telegram.")],
     "faq": [("Which supplements have the strongest evidence?", "Group A of the Australian Institute of Sport: sports foods such as protein powder, medical supplements like iron or vitamin D when there is a deficiency, and performance supplements: caffeine, creatine, beta-alanine, bicarbonate and nitrates."),
             ("How much creatine should I take?", "3 to 5 g a day at any time is enough; stores saturate within a few weeks, with no loading phase or sugar needed."),
             ("How much caffeine before a workout?", "3 to 6 mg per kilo about an hour before. 1 to 3 mg per kilo already helps with fatigue, and above 6 mg per kilo jitters and poor sleep increase."),
             ("Do I need BCAAs?", "If you eat enough protein, BCAAs offer no extra benefit: a meal or a complete protein shake is a better choice."),
             ("If I buy only one supplement, which should it be?", "Creatine monohydrate: it is cheap, safe and has the most evidence for anyone who lifts."),
             ("What happens after the 7-day free trial?", "Nothing is charged automatically. If you like it, choose a pack. If not, you just stop getting the plan.")]},
]

# Días de descanso y semanas de descarga (EE. UU., «rest days» / «deload week»; siguiente de la vuelta 22):
# todo sale del texto en inglés de las guías ya publicadas guia-recuperacion-activa-y-deuda-de-oxigeno.html,
# guia-mesociclos-y-semanas-de-descarga.html, guia-sobreentrenamiento-como-evitarlo.html,
# guia-fatiga-recuperacion-y-carga-percibida.html y guia-supercompensacion-y-modelos-de-adaptacion.html; no se añade ningún dato nuevo.
REST_BODY = (
    '<section class="s" id="why"><div class="w"><h2>Why rest days make you stronger</h2>'
    '<p class="lead">Every session produces two effects at once: it improves fitness, which builds slowly and fades slowly, and it creates fatigue, which rises fast and also disappears fast. Your performance on a given day is fitness minus fatigue. That is why, after a few easy days, you perform better.</p>'
    '<p>Load and rest must go hand in hand. If you stack loads with too little rest, you never recover and performance falls. If you leave too long between sessions, you stall. Only when load and rest are well matched does performance climb step by step.</p>'
    '<div style="overflow-x:auto"><table class="rt"><tr><th>Scenario</th><th>Outcome</th></tr>'
    '<tr><td>Single isolated load</td><td>Back to baseline</td></tr>'
    '<tr><td>Loads with too little rest</td><td>Performance drops</td></tr>'
    '<tr><td>Loads too far apart</td><td>Plateau</td></tr>'
    '<tr><td>Well matched load and rest</td><td>Steady improvement</td></tr></table></div>'
    '</div></section>'
    '<section class="s"><div class="w"><h2>What to do on a rest day</h2><div class="g4">'
    '<div class="c"><h3>48 hours per muscle</h3><p>Allow at least 48 hours before loading the same muscle group hard again, especially if you feel intense soreness.</p></div>'
    '<div class="c"><h3>Move gently</h3><p>On rest days, walk or do light mobility instead of staying still all day. Active recovery at about 50% of VO2max, like easy cycling or walking, helps clear lactate and restore glycogen.</p></div>'
    '<div class="c"><h3>Eat for recovery</h3><p>Have a meal with protein and carbohydrates in the hours after training, and spread protein through the day.</p></div>'
    '<div class="c"><h3>Sleep on a schedule</h3><p>Prioritize getting enough sleep on a regular schedule. Recovery does not happen in the gym but between sessions.</p></div>'
    '</div>'
    '<div style="overflow-x:auto;margin-top:14px"><table class="rt"><tr><th>Type</th><th>Examples</th><th>Main benefit</th></tr>'
    '<tr><td>Passive</td><td>Massage, rest</td><td>Relaxation</td></tr>'
    '<tr><td>Active</td><td>Walking, easy cycling (50% VO2max)</td><td>PCr, lactate and glycogen recovery</td></tr></table></div>'
    '<p class="note" style="margin-top:14px">DAZ coach tip: the day after a heavy leg session, do 20 minutes of easy cycling or walking: you will feel less stiff than if you sit all day.</p>'
    '</div></section>'
    '<section class="s"><div class="w"><h2>Deload weeks: a planned rest from hard training</h2>'
    '<p>A deload is an easier training week to clear accumulated fatigue without losing what you gained. The most common approach is to cut volume roughly in half, keeping the same exercises and a similar load but far from failure, around RIR 4 or 5. Another option is to keep the sets and lower the weight. It is not about stopping training, but about continuing to move with less stress.</p>'
    '<div style="overflow-x:auto"><table class="rt"><tr><th>Week</th><th>Weekly sets</th><th>Target RIR</th><th>Note</th></tr>'
    '<tr><td>1</td><td>10</td><td>3-4</td><td>Adaptation</td></tr>'
    '<tr><td>2</td><td>12</td><td>2-3</td><td>Increase volume</td></tr>'
    '<tr><td>3</td><td>14</td><td>2</td><td>Progressive loading</td></tr>'
    '<tr><td>4</td><td>16</td><td>0-1</td><td>Hardest week</td></tr>'
    '<tr><td>5</td><td>8</td><td>4-5</td><td>Deload</td></tr></table></div>'
    '<p class="note" style="margin-top:14px">Sample 5-week hypertrophy mesocycle (sets per muscle). Schedule a deload week, with fewer sets or lighter weights, every 4 to 8 weeks of hard training. Put the deload on the calendar from day one: if you wait until you feel wrecked, you will already have lost several quality sessions.</p>'
    '</div></section>'
    '<section class="s"><div class="w"><h2>Signs you need more rest</h2>'
    '<p>Performance drops two sessions in a row with the same load, session effort feels higher than usual, you sleep worse, you have persistent joint aches or you struggle to get motivated. One or two isolated signs do not mean you are overtrained, but several together for days are a reason to ease off.</p>'
    '<div style="overflow-x:auto"><table class="rt"><tr><th>Area</th><th>Signs</th></tr>'
    '<tr><td>Performance</td><td>Less strength, power or endurance; more technical errors</td></tr>'
    '<tr><td>Physiology</td><td>Altered resting pulse; high pulse on easy efforts</td></tr>'
    '<tr><td>Rest</td><td>Disturbed sleep and appetite</td></tr>'
    '<tr><td>Mood</td><td>Irritability, low motivation</td></tr></table></div>'
    '<p style="margin-top:14px">Not everything comes from the gym: poor sleep, poor eating, work stress or personal problems all add up. In a calorie deficit or with little sleep, lower volume. If symptoms persist for more than a couple of weeks despite rest, see a doctor to rule out other causes such as anemia, infections or hormonal issues.</p>'
    '<p class="note" style="margin-top:14px">DAZ coach tip: each morning, rate your sleep, energy and soreness from 1 to 5: if the total drops several days in a row, it is time for an easy session or rest.</p>'
    '<div class="ctas" style="margin-top:18px"><a class="b g" href="start.html?lang=en">🎁 Get your training plan free for 7 days</a></div>'
    '<p class="note more" style="margin-top:8px"><a href="guia-recuperacion-activa-y-deuda-de-oxigeno.html?lang=en">Full guide: active recovery</a> · '
    '<a href="guia-mesociclos-y-semanas-de-descarga.html?lang=en">Full guide: mesocycles and deload weeks</a> · '
    '<a href="guia-sobreentrenamiento-como-evitarlo.html?lang=en">Full guide: overtraining</a> · '
    '<a href="how-many-sets-per-muscle-per-week.html">How many sets per muscle per week</a> · <a href="progressive-overload.html">Progressive overload</a> · <a href="how-to-build-muscle.html">How to build muscle</a></p>'
    '</div></section>')

PAGES += [
    {"file": "rest-days-and-deload-week.html", "lang": "en", "pair": "guia-mesociclos-y-semanas-de-descarga.html", "no_creds": True, "body": REST_BODY,
     "title": "Rest Days & Deload Weeks: How Much Recovery You Need",
     "desc": "How many rest days you need to build muscle: 48 hours per muscle, active recovery, a deload every 4-8 weeks and the signs you need more rest. Free 7-day plan.",
     "kicker": "Training · Recovery", "h1": "Rest days and deload weeks: how to recover so you keep progressing",
     "lead": "Training makes you fitter and more tired at the same time. Rest days and a planned deload clear the fatigue so the fitness you gained can show. Here is how much rest you need, what to do on rest days and when to deload.",
     "points": [("48 hours per muscle", "Allow at least 48 hours before loading the same muscle group hard again."),
                ("A deload every 4-8 weeks", "Half the volume at RIR 4-5: you keep moving with less stress."),
                ("Your plan, free for 7 days", "Your free plan sets your workout and meals in grams, every morning on Telegram.")],
     "faq": [("How many rest days do I need to build muscle?", "Allow at least 48 hours before loading the same muscle group hard again, especially if you feel intense soreness."),
             ("What should I do on a rest day?", "Walk or do light mobility instead of staying still all day, eat protein and carbohydrates, and sleep on a regular schedule."),
             ("What is a deload week?", "An easier training week to clear accumulated fatigue without losing what you gained. The most common approach is to cut volume roughly in half and train far from failure, around RIR 4 or 5."),
             ("How often should I deload?", "Every 4 to 8 weeks of hard training. Bring it forward if performance drops two sessions in a row with the same load."),
             ("What are the signs I need more rest?", "Falling performance, higher effort than usual, worse sleep, persistent joint aches or low motivation. Several together for days are a reason to ease off."),
             ("What happens after the 7-day free trial?", "Nothing is charged automatically. If you like it, choose a pack. If not, you just stop getting the plan.")]},
]

def e(s):
    return html.escape(s, quote=True)


# Cuántas calorías para ganar músculo (EE. UU., «how many calories to build muscle»; siguiente de la vuelta 23):
# todo sale del texto en inglés de las guías ya publicadas guia-calcular-calorias-metabolismo-basal-y-actividad.html
# (fórmulas, factores de actividad y ejemplo de 80 kg) y guia-ganar-masa-muscular-superavit-limpio.html (superávit,
# estudio de 740 frente a 390 kcal, ritmo de ganancia y ajuste de 150 kcal); solo se añaden libras y pies
# (80 kg = 176 lb; 180 cm = 5 ft 11 in; 0,2-0,4 kg = 0,4-0,9 lb) y la suma 2.760 + 300/500 = 3.060-3.260 kcal.
CAL_BODY = (
    '<section class="s" id="steps"><div class="w"><h2>Step 1 · Find your maintenance calories</h2>'
    '<p class="lead">Your daily expenditure is made up of basal metabolism, food digestion and activity. Basal metabolism is the energy your body spends just staying alive at rest and accounts for about 60 percent of the total; digesting food is around 10 percent; the rest is your workouts and all the moving you do outside them.</p>'
    '<p>Mifflin-St Jeor is a good choice for most people. Cunningham uses fat-free mass, so it is the most accurate if you know your body composition. Harris-Benedict, the oldest, can overestimate basal metabolism by 10 to 15 percent, especially in lean people. Always enter weight in kilos, height in centimeters and age in years, then multiply by your activity factor.</p>'
    '<div style="overflow-x:auto"><table class="rt"><tr><th>Item</th><th>Men</th><th>Women</th></tr>'
    '<tr><td>Mifflin-St Jeor</td><td>10 x weight + 6.25 x height - 5 x age + 5</td><td>10 x weight + 6.25 x height - 5 x age - 161</td></tr>'
    '<tr><td>Cunningham</td><td>370 + 21.6 x fat-free mass (kg)</td><td>370 + 21.6 x fat-free mass (kg)</td></tr>'
    '<tr><td>Sedentary</td><td>x 1.2</td><td>x 1.2</td></tr>'
    '<tr><td>Light (1-3 days)</td><td>x 1.375</td><td>x 1.375</td></tr>'
    '<tr><td>Moderate (3-5 days)</td><td>x 1.55</td><td>x 1.55</td></tr>'
    '<tr><td>High (6-7 days)</td><td>x 1.725</td><td>x 1.725</td></tr>'
    '<tr><td>Very high (two-a-days or physical job)</td><td>x 1.9</td><td>x 1.9</td></tr></table></div>'
    '</div></section>'
    '<section class="s"><div class="w"><h2>Step 2 · Add 300 to 500 kcal a day</h2><div class="g4">'
    '<div class="c"><h3>+300 to 500 kcal</h3><p>To build muscle, add 300 to 500 kcal a day to your maintenance calories. That moderate surplus is enough to grow with little fat.</p></div>'
    '<div class="c"><h3>More is not faster</h3><p>In a study in athletes, eating about 740 extra kcal a day instead of 390 gave similar lean mass gains but 15 to 20 percent more fat.</p></div>'
    '<div class="c"><h3>Protein 1.6-2.2 g/kg</h3><p>About 0.7 to 1 g per pound of body weight. Going higher rarely adds anything.</p></div>'
    '<div class="c"><h3>Fat 20-30% of calories</h3><p>The rest comes from carbs, about 4-5 g/kg or more (1.8 to 2.3 g per pound), to fuel hard sessions.</p></div>'
    '</div></div></section>'
    '<section class="s"><div class="w"><h2>Example: a 30-year-old man, 176 lb (80 kg), 5 ft 11 in (180 cm)</h2>'
    '<div style="overflow-x:auto"><table class="rt"><tr><th>Item</th><th>Amount</th><th>Calculation</th></tr>'
    '<tr><td>Basal metabolism (Mifflin-St Jeor)</td><td>1,780 kcal</td><td>10 x 80 + 6.25 x 180 - 5 x 30 + 5</td></tr>'
    '<tr><td>Maintenance (lifts 4 days, desk job)</td><td>about 2,760 kcal</td><td>1,780 x 1.55</td></tr>'
    '<tr><td>Calories to build muscle</td><td>about 3,060-3,260 kcal</td><td>2,760 + 300 to 500</td></tr>'
    '<tr><td>Expected weekly gain</td><td>0.4-0.9 lb (0.2-0.4 kg)</td><td>0.25-0.5% of body weight</td></tr></table></div>'
    '<p class="note" style="margin-top:14px">Remember to do the multiplications first and then the additions and subtractions. Prefer not to do the math? Use the <a href="calculadoras.html?lang=en">free calorie calculator</a>.</p>'
    '</div></section>'
    '<section class="s"><div class="w"><h2>Step 3 · Formulas estimate, your body decides</h2>'
    '<p>No formula is exact: they are based on population averages, and you may sit above or below. Follow the plan for 2 to 3 weeks, review weight, measurements and how you feel, and adjust. A reasonable gain is usually 0.25 to 0.5 percent of body weight per week, closer to the top if you are a beginner. If you gain much faster, you are probably adding extra fat: cut about 150 kcal. If your weight does not move in two or three weeks, add the same amount.</p>'
    '<p class="note" style="margin-top:14px">DAZ coach tip: weigh yourself 3 or 4 mornings a week under the same conditions and use the weekly average; it will tell you far better than any formula whether your calories are right.</p>'
    '<div class="ctas" style="margin-top:18px"><a class="b g" href="start.html?lang=en">🎁 Get your calories and meals set free for 7 days</a></div>'
    '<p class="note more" style="margin-top:8px"><a href="guia-calcular-calorias-metabolismo-basal-y-actividad.html?lang=en">Full guide: how to calculate your calories</a> · '
    '<a href="guia-ganar-masa-muscular-superavit-limpio.html?lang=en">Full guide: building muscle with a lean surplus</a> · <a href="how-to-build-muscle.html">How to build muscle</a> · '
    '<a href="how-much-protein-per-day.html">How much protein per day</a> · <a href="calorie-deficit-to-lose-fat.html">Calorie deficit to lose fat</a></p>'
    '</div></section>')

PAGES += [
    {"file": "how-many-calories-to-build-muscle.html", "lang": "en", "pair": "guia-calcular-calorias-metabolismo-basal-y-actividad.html", "no_creds": True, "body": CAL_BODY,
     "title": "How Many Calories to Build Muscle: Surplus Calculator Guide",
     "desc": "How many calories to build muscle: find maintenance with Mifflin-St Jeor, add 300-500 kcal a day, and adjust every 2-3 weeks. Worked example in pounds. Free 7-day plan.",
     "kicker": "Nutrition · Muscle gain", "h1": "How many calories to build muscle: maintenance plus 300 to 500 a day",
     "lead": "Estimate your maintenance calories with a formula such as Mifflin-St Jeor and your activity factor, then add 300 to 500 kcal a day. Eating more does not build muscle faster; it adds fat. Check your weight every week and adjust.",
     "points": [("Maintenance first", "Basal metabolism x activity factor gives the calories that keep your weight stable."),
                ("+300 to 500 kcal", "A moderate surplus builds muscle with little fat."),
                ("Your plan, free for 7 days", "Your free plan sets your workout and meals in grams, every morning on Telegram.")],
     "faq": [("How many calories do I need to build muscle?", "Your maintenance calories plus 300 to 500 kcal a day. Estimate maintenance with a formula such as Mifflin-St Jeor multiplied by your activity factor, then adjust with your real results."),
             ("How do I calculate my maintenance calories?", "With Mifflin-St Jeor: 10 x weight in kg + 6.25 x height in cm - 5 x age + 5 for men, or - 161 for women. Multiply by your activity factor, for example 1.55 if you train 3-5 days a week."),
             ("Is a bigger surplus better for building muscle?", "No. In a study in athletes, eating about 740 extra kcal instead of 390 gave similar lean mass gains but 15 to 20 percent more fat."),
             ("How fast should I gain weight when bulking?", "About 0.25 to 0.5 percent of body weight per week, closer to the top if you are a beginner. Faster usually means extra fat: cut about 150 kcal."),
             ("How much protein do I need while building muscle?", "Between 1.6 and 2.2 g per kilo of body weight, about 0.7 to 1 g per pound."),
             ("What happens after the 7-day free trial?", "Nothing is charged automatically. If you like it, choose a pack. If not, you just stop getting the plan.")]},
]

def page(pg):
    t = T[pg["lang"]]
    L = pg["lang"]
    url = f"{SITE}/{pg['file']}"
    faq_ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pg["faq"]]},
        {"@type": "Service", "name": pg["h1"], "serviceType": "Online fitness and nutrition coaching", "areaServed": ["US", "ES"],
         "provider": {"@type": "Organization", "name": "DAZ Performance", "url": SITE + "/", "parentOrganization": {"@type": "Organization", "name": "Community16 LLC"}},
         "offers": [{"@type": "Offer", "name": n, "price": p.replace("€", "").replace(",", ".").strip(), "priceCurrency": "EUR", "url": u}
                    for _, n, p, _, u, _ in t["p"][1:]]}]}
    plans = "".join(
        f'<div class="c{" best" if i == 4 else ""}"><div style="font-size:1.6rem">{ic}</div><h3>{e(n)}</h3>'
        f'<div class="pr">{e(p)}{"" if i == 0 else f" <small>{t["per"]}</small>"}</div><p>{e(d)}</p>'
        f'<a class="b {"g" if i in (0, 4) else "o"}" href="{e(u)}"{"" if i == 0 else " target=\"_blank\" rel=\"noopener\""}>{e(btn)}</a></div>'
        for i, (ic, n, p, d, u, btn) in enumerate(t["p"]))
    steps = "".join(f'<div class="c"><div class="n">{i + 1}</div><h3>{e(a)}</h3><p>{e(b)}</p></div>' for i, (a, b) in enumerate(t["steps"]))
    pts = "".join(f'<div class="c"><h3>{e(a)}</h3><p>{e(b)}</p></div>' for a, b in pg["points"])
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in pg["faq"])
    creds = "".join(f"<span>🎓 {e(c)}</span>" for c in t["creds"])
    return f"""<!DOCTYPE html>
<html lang="{L}" data-lang="{L}">
<head>
<meta charset="UTF-8" /><meta name="viewport" content="width=device-width, initial-scale=1.0" />
<script>try{{localStorage.setItem('daz_lang','{L}')}}catch(x){{}}</script>
<title>{e(pg['title'])}</title>
<meta name="description" content="{e(pg['desc'])}" />
<link rel="canonical" href="{url}" />
<link rel="alternate" hreflang="{L}" href="{url}" />
<link rel="alternate" hreflang="{'es' if L == 'en' else 'en'}" href="{SITE}/{pg['pair']}" />
<link rel="icon" href="/favicon.ico" sizes="any" /><link rel="icon" type="image/png" sizes="192x192" href="/assets/logo-192.png" />
<meta name="theme-color" content="#0b0b0b" />
<meta property="og:type" content="website" /><meta property="og:site_name" content="DAZ Performance" />
<meta property="og:title" content="{e(pg['title'])}" /><meta property="og:description" content="{e(pg['desc'])}" />
<meta property="og:url" content="{url}" /><meta property="og:image" content="{SITE}/assets/og-image.jpg" />
<meta name="twitter:card" content="summary_large_image" />
<script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>
<style>{CSS}</style>
</head>
<body>
<section class="hero"><div class="w">
<span class="k">{e(pg['kicker'])}</span><h1>{e(pg['h1'])}</h1><p class="lead">{e(pg['lead'])}</p>
<div class="ctas"><a class="b g" href="start.html?lang={L}">🎁 {e(t['trial'])}</a><a class="b o" href="#plans">{e(t['plans'])}</a></div>
<p class="note">{e(t['nocard'])}</p>
</div></section>
<section class="s"><div class="w"><div class="g3">{pts}</div></div></section>
{routine_html(L) if pg.get("routine") else ""}{beginner_html(L) if pg.get("beginner") else ""}{pg.get("body", "")}
<section class="s"><div class="w"><h2>{e(t['how'])}</h2><div class="g3">{steps}</div></div></section>
<section class="s" id="plans"><div class="w"><h2>{e(t['plans_t'])}</h2><div class="g5">{plans}</div><p class="note" style="margin-top:14px">💳 {e(t['eur'])}</p></div></section>
{"" if pg.get("no_creds") else f"""<section class="s"><div class="w"><h2>{e(t['coach'])}</h2><div class="cred">{creds}</div></div></section>
"""}<section class="s"><div class="w"><h2>{e(t['faq'])}</h2>{faq}
<div class="ctas" style="margin-top:22px"><a class="b g" href="start.html?lang={L}">🎁 {e(t['trial'])}</a></div></div></section>
<footer class="f"><p>DAZ Performance · Community16 LLC · <a href="{t['home']}">dazperformance.com</a> · <a href="{pg['pair']}">{e(t['other'])}</a> · <a href="legal.html">Legal</a></p><p style="margin-top:6px">{e(t['disc'])}</p><p style="margin-top:6px"><a href="https://www.instagram.com/dazperformance.oficial/" target="_blank" rel="noopener">Instagram @dazperformance.oficial</a></p></footer>
<script src="nav.js"></script><script src="/support.js" defer></script>
<script src="self-heal.js"></script>
</body>
</html>
"""


def main(solo=None):
    """Sin argumentos rehace todas; con nombres de archivo, solo esas (p. ej. una página nueva)."""
    for pg in PAGES:
        if solo and pg["file"] not in solo:
            continue
        with open(pg["file"], "w", encoding="utf-8") as f:
            f.write(page(pg))
        print("OK", pg["file"])


if __name__ == "__main__":
    import sys
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    main(sys.argv[1:] or None)
