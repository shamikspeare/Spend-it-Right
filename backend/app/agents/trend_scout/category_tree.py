# sector -> category -> (what belongs there, words that mark a video as clearly about it)
TREE={
'Beauty and personal care':{
 'Skincare':('sunscreen, moisturiser, face wash, serum, acne cream, toner, lip balm',r'skin ?care|sun ?screen|moisturi[sz]er|face ?wash|serum|acne|pimple|glowing skin|dark spots|face pack'),
 'Makeup':('lipstick, foundation, kajal, eyeliner, compact, bridal makeup',r'make ?up|lipstick|foundation|kajal|eyeliner|concealer'),
 'Hair care':('shampoo, hair oil, conditioner, hair colour, hair dryer, hairstyle',r'hair ?care|hair ?fall|hair growth|shampoo|hair oil|hair ?styles?|hair ?cut'),
 'Fragrance and grooming':('perfume, deodorant, beard trimmer, razor, shaving, men grooming, body wash',r'perfume|fragrance|deodorant|beard|grooming|trimmer|shaving')},
'Fashion and accessories':{
 'Clothing and ethnic wear':('saree, kurti, dress, jeans, t-shirt, outfits, fashion haul, lehenga',r'saree|sari\b|kurtis?|lehenga|outfits?|clothing haul|fashion haul|fashion|blouse'),
 'Jewellery and watches':('gold jewellery, earrings, necklace, bangles, wristwatch',r'jewell?ery|earrings?|necklace|bangles?|mangalsutra'),
 'Footwear and bags':('shoes, sneakers, sandals, handbag, backpack, luggage',r'sneakers?|\bshoes?\b|footwear|hand ?bags?|backpacks?')},
'Food and drink':{
 'Everyday cooking and recipes':('home cooked meals, curry, sabzi, dal, rice, biryani, chicken, paneer, cooking oil, spices, masala, atta',r'recipes?|sabzi|curry|biryani|paneer|chicken|masala|\bdal\b|cooking'),
 'Snacks, sweets and baking':('biscuits, chips, chocolate, namkeen, cake, ice cream, mithai, noodles',r'snacks?|\bcakes?\b|sweets|mithai|halwa|laddu|ladoo|chocolate|cookies|baking|ice ?cream|samosa|pakora'),
 'Street food and restaurants':('street food, restaurant, cafe, food delivery app, food vlog, dhaba',r'street food|restaurants?|\bcafe\b|dhaba|food (?:vlog|tour|review)|buffet'),
 'Drinks, tea and coffee':('tea, coffee, juice, soft drink, energy drink, milk, lassi, mocktail',r'\btea\b|\bchai\b|coffee|juice|milk ?shake|lassi|mocktail|smoothie|soft drink')},
'Health and fitness':{
 'Fitness and gym':('gym workout, exercise, dumbbells, treadmill, home workout, muscle building',r'workout|\bgym\b|exercises?|bodybuilding|muscle|\babs\b'),
 'Nutrition and weight loss':('whey protein, vitamins, supplements, diet plan, weight loss, health food, oats',r'protein|weight loss|fat loss|\bdiet\b|supplements?|vitamin|creatine|calories'),
 'Yoga and mental wellness':('yoga, meditation, sleep, stress, anxiety, mattress for better sleep',r'\byoga\b|meditation|anxiety|depression|mental health|pranayam'),
 'Medicine and health conditions':('diabetes, blood pressure, doctor, hospital, medicine, home remedies, ayurveda, health check, thermometer',r'diabet|blood (?:sugar|pressure)|doctor|disease|symptoms|treatment|ayurved|cholesterol|thyroid|kidney|liver')},
'Electronics and gadgets':{
 'Mobile phones':('smartphone, iphone, android phone, budget phone, phone case, mobile charger',r'smart ?phones?|iphone|phones? under|redmi|realme|oneplus|\bvivo\b|\boppo\b|samsung galaxy|pixel \d'),
 'Laptops and computers':('laptop, gaming PC, monitor, keyboard, printer, graphics card, macbook, tablet',r'laptops?|macbook|gaming pc|pc build|graphics card|\brtx\b|\bssd\b|keyboard'),
 'Audio and wearables':('earbuds, headphones, bluetooth speaker, soundbar, smartwatch, fitness band',r'earbuds|head ?phones?|\btws\b|sound ?bar|bluetooth speaker|smart ?watch|fitness band'),
 'Cameras and creator gear':('camera, drone, tripod, microphone, video editing, photography',r'\bcameras?\b|\bdslr\b|\bdrone\b|photography|gimbal|video editing|premiere pro'),
 'TV and home appliances':('television, smart TV, refrigerator, washing machine, dishwasher, air conditioner, air cooler, microwave, vacuum cleaner, water purifier, air fryer, mixer grinder, geyser',r'smart tv|\btv (?:review|under|unboxing)|washing machine|refrigerator|\bfridge\b|air conditioner|dish ?washer|air fryer|vacuum cleaner|water purifier|microwave|mixer grinder|air cooler')},
'Software and AI':{
 'AI and apps':('chatgpt, AI tools, mobile apps, software, app review, automation',r'chatgpt|\bai tools?\b|\bgemini\b|artificial intelligence|\bai agents?\b|best apps|mobile apps?|midjourney'),
 'Coding and tech careers':('programming course, web development, python, data science, software engineer job',r'\bcoding\b|programming|javascript|python|web dev|data science|\breact\b|software engineer|\bdsa\b|\bdevops\b')},
'Vehicles':{
 'Cars':('car, SUV, electric car, car accessories, car insurance review, tyres',r'\bsuv\b|car review|electric car|\bcars?\b (?:review|launch|under)|mahindra|\btata (?:nexon|harrier|punch|sierra)|maruti|hyundai|creta|fortuner'),
 'Bikes and scooters':('motorcycle, scooter, electric scooter, helmet, riding gear, bike ride',r'motorcycle|electric scooter|royal enfield|\bktm\b|bike review|super ?bikes?|bike ride|\bscooty?\b')},
'Money and business':{
 'Stock market and trading':('stocks, demat account, IPO, trading app, crypto, nifty',r'stock market|share market|nifty|intraday|\btrading\b|\bipo\b|option chain|crypto|bitcoin'),
 'Investing and savings':('mutual fund, SIP, fixed deposit, gold investment, retirement, tax saving, income tax',r'mutual funds?|\bsip\b|investing|invest(?:ment)?s?\b|income tax|\bitr\b|tax sav|\bppf\b|\bnps\b|retirement|personal finance'),
 'Banking, cards and loans':('credit card, bank account, personal loan, home loan, UPI payment app, insurance, health insurance',r'credit cards?|\bloans?\b|\bemi\b|insurance|bank account|\bupi\b|\bcibil\b|debit card'),
 'Startups and business':('startup, small business, side income, entrepreneurship, business software, marketing',r'start ?ups?|business ideas?|entrepreneur|small business|side hustle|passive income|\bmarketing\b|founder|earn money'),
 'Property and real estate':('flat, apartment, plot, house buying, home construction, interior design company',r'real estate|property|\bflats?\b|apartments?|\bvilla\b|construction cost|\bbhk\b')},
'Education and careers':{
 'School and board exams':('class 10, class 12, NCERT, school tuition app, maths, science, stationery',r'class ?(?:6|7|8|9|10|11|12)|ncert|cbse|board exams?|one shot|chapter'),
 'Entrance and government exams':('JEE, NEET, UPSC, SSC, bank exam, coaching, government job',r'\bjee\b|\bneet\b|\bupsc\b|\bssc\b|\bias\b|govt job|sarkari|\bgate 20|banking exam|current affairs'),
 'Languages and study abroad':('spoken English app, IELTS, study abroad, student visa, university, college',r'spoken english|english speaking|learn english|ielts|study abroad|student visa|vocabulary|english grammar'),
 'Science and knowledge':('science facts, space, history, psychology, documentaries, books',r'\bisro\b|\bnasa\b|\bspace\b|physics|science|history of|universe|\bfacts\b|book summary|psychology')},
'Travel':{
 'Trips and destinations':('holiday package, tourist places, Goa, Kashmir, Thailand, travel vlog, camping, travel insurance',r'travel (?:vlog|guide)|tourist|\btrip\b|\btour\b(?! house)|\bgoa\b|kashmir|ladakh|thailand|\bbali\b|itinerary|camping|trek'),
 'Flights, trains and hotels':('flight booking, airline, train journey, hotel, resort, bus, airport lounge',r'flights?\b|airlines?|business class|train journey|vande bharat|\bhotels?\b|resort|sleeper bus|airport')},
'Home and family':{
 'Home decor and furniture':('sofa, bed, mattress, curtains, home decor, home tour, wall paint, lighting, gardening, plants',r'home decor|home ?tour|house ?tour|furniture|interior|room makeover|gardening|\bplants?\b'),
 'Cleaning and kitchen care':('detergent, dishwash liquid, floor cleaner, kitchen organiser, cookware, kitchen tools',r'cleaning|organi[sz](?:ation|er|ing)|kitchen (?:tips|tour|tools|items|products)|cookware|detergent'),
 'Baby, kids and parenting':('diapers, baby food, toys, pregnancy, parenting, school kids, baby lotion',r'pregnan|\bbaby\b|parenting|new ?born|\btoys?\b|kids? (?:food|lunch|activities)|delivery vlog'),
 'Pets and animals':('dog food, cat food, puppy, pet grooming, aquarium, veterinary',r'\bdogs?\b|\bpupp(?:y|ies)\b|\bcats?\b|kitten|\bpets?\b|aquarium|\bparrot'),
 'Daily life and family vlogs':('daily routine vlog, family vlog, shopping vlog, village life',r'daily vlog|family vlog|my (?:morning|night) routine|day in my life|daily routine|mini vlog'),
 'Weddings and festivals':('wedding, bridal, diwali gifts, festival decoration, rakhi, holi, pooja items',r'wedding|shaadi|haldi|mehendi|diwali|deepavali|\bholi\b|rakhi|raksha bandhan|navratri|ganesh chaturthi|karwa ?chauth')},
'Gaming':{
 'Mobile games':('BGMI, Free Fire, mobile esports, gaming phone gameplay, ludo app',r'\bbgmi\b|\bpubg|free ?fire|clash (?:of|royale)|mobile legends|brawl stars'),
 'PC and console games':('GTA, Minecraft, Roblox, PlayStation, Xbox, horror game, gaming console, game controller',r'\bgta|minecraft|roblox|play ?station|\bps5\b|\bxbox\b|horror game|gameplay|valorant|granny')},
'Entertainment':{
 'Comedy and challenges':('comedy sketch, stand up, roast, prank, challenge video, party games',r'comedy|stand ?up|\broast|\bprank|challenge|funny'),
 'Films, shows and music':('movie, web series, streaming subscription, songs, trailer, anime, concert tickets',r'movie|trailer|web series|\bsongs?\b|anime|netflix|bigg boss|\bott\b|box office|dance'),
 'Podcasts and interviews':('podcast, celebrity interview, talk show',r'podcast|interview'),
 'Sports':('cricket bat, IPL, football, kabaddi, sports shoes, sports app',r'cricket|\bipl\b|football|\bfifa\b|virat|\bdhoni\b|kabaddi|badminton|olympic'),
 'Devotion and astrology':('puja, bhajan, temple, astrology, horoscope, incense',r'temple|mandir|bhajan|\bpuja\b|pooja|astrolog|horoscope|rashifal|krishna|shiva|hanuman'),
 'News and politics':('news, election, government, politics, war, court',r'\bmodi\b|rahul gandhi|\bbjp\b|congress|election|breaking news|\bnews\b|parliament|supreme court|trump|pakistan|geopolitics')}}
CATS=[(s,c,t,r) for s,v in TREE.items() for c,(t,r) in v.items()]
if __name__=='__main__':print(len(TREE),len(CATS))
