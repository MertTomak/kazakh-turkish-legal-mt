# Judge vs human disagreements

100 human-labelled items; 74 where at least one judge differs from the human decision. Systems are shown by name; the humans saw only A and B.

| Judge | opposite system | judge undecided | human undecided | tie vs review |
|---|---:|---:|---:|---:|
| J1 Gemini | 13 | 20 | 5 | 1 |
| J2 Groq | 8 | 43 | 3 | 1 |
| J3 Ollama | 19 | 32 | 3 | 3 |

*opposite system* means the judge picked the other system than the human; those are the items to read first.

## LD000699LD

**Human:** pivot  |  **J1 Gemini:** direct  |  **J2 Groq:** direct  |  **J3 Ollama:** review  |  **Council:** direct

- KK: Өздеріңіз білесіздер, оған тек дайындығы бар және дарынды балалар ғана өте алады.
- EN: As you may know, they can be attended only by well-prepared or talented children.
- RU: Как вы знаете, туда могут попасть только подготовленные или талантливые дети.
- TR reference: Bildiğiniz gibi sadece iyi hazırlanmış veya yetenekli çocuklar katılabiliyor.
- direct: Bildiğiniz gibi, sadece hazırlıklı ve yetenekli çocuklar bunu yapabilir.
- pivot: Bildiğiniz gibi, bunu sadece yetenekli çocuklar yapabilir.
- human (batuhan): pivot
- J1 Gemini (opposite system): round 1: B correctly includes both 'дайындығы бар' (hazırlıklı) and 'дарынды' (yetenekli), whereas A omitted 'hazırlıklı'. / round 2: B omits "дайындығы бар" (hazırlıklı).
- J2 Groq (opposite system): round 1: Includes both preparation and talent / round 2: A includes both "prepared" and "talented" children.
- J3 Ollama (judge undecided): round 1: B, 'дайындығы бар және дарынды' ifadesini tam olarak korur. / round 2: B daha doğal ve hukuki bir ifade sunar.

## LD001302LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** tie  |  **J3 Ollama:** direct  |  **Council:** review

- KK: Сарапшылардың пікірінше, тау шаңғысы курортына баратын бір турист теңізге барған кездегіден 6 есе көп ақша жұмсайды.
- EN: Experts believe that one tourist who visits a ski resort spends 6 times more than during a trip to the sea.
- RU: Эксперты считают, что один турист, который посещают горнолыжный курорт, тратит в 6 раз больше, чем во время поездки на море.
- TR reference: Uzmanlar, kayak merkezini ziyaret eden bir turistin, deniz gezisinden 6 kat daha fazla harcama yaptığına inanıyor.
- direct: Uzmanlara göre, bir turistin dağ kayak kurortuna gitmesi, denize gitmesinden 6 kat daha fazla para harcamasını gerektirir.
- pivot: Uzmanlara göre, bir kayak merkezine giden bir turist denize giderken yaptığından 6 kat daha fazla para harcıyor.
- human (batuhan): pivot
- J2 Groq (judge undecided): round 1: Both maintain 6‑fold cost difference / round 2: Both preserve 6‑times higher spending comparison.
- J3 Ollama (opposite system): round 1: A, 'denize gitmesinden 6 kat daha fazla' ifadesi daha doğru ve yasal bağlamda daha doğal. / round 2: B, 'dağ kayak kurortuna gitmesi' ifadesi daha doğru ve yasal bağlamda daha doğal.

## LD001509LD

**Human:** pivot  |  **J1 Gemini:** direct  |  **J2 Groq:** direct  |  **J3 Ollama:** direct  |  **Council:** direct

- KK: Ал, еңбек өнімділігін 30 пайызға арттыру.
- EN: And labour productivity by 30 percent.
- RU: А производительность труда – на 30 процентов.
- TR reference: Ve emek verimliliği yüzde 30 arttı.
- direct: İş verimliliğini yüzde 30 oranında artırmak.
- pivot: Ve emek verimliliği yüzde 30 artacak.
- human (batuhan): pivot
- J1 Gemini (opposite system): round 1: A correctly preserves the infinitive target structure, whereas B changes the verb to an intransitive future tense. / round 2: B accurately preserves the infinitive objective structure of the source, whereas A alters it to an indicative future clause.
- J2 Groq (opposite system): round 1: Correct imperative form. / round 2: Preserves imperative to increase productivity by 30%.
- J3 Ollama (opposite system): round 1: A, құқықтық стильде және дәл. / round 2: B daha doğal ve hukuki bir ifade sunar.

## LD001927LD

**Human:** pivot  |  **J1 Gemini:** direct  |  **J2 Groq:** review  |  **J3 Ollama:** review  |  **Council:** review

- KK: Таза киім-кешекті беру және жуу гигиена талаптарына сәйкес қамтамасыз етілуі қажет.
- EN: Underclothing shall be changed and washed as often as necessary for the maintenance of hygiene.
- RU: Стирку и выдачу свежего белья следует обеспечивать в соответствии с требованиями гигиены.
- TR reference: Hijyenin sağlanması için iç çamaşırları gerektiği sıklıkta değiştirilmeli ve yıkanmalıdır.
- direct: Temiz kıyafetlerin verilmesi ve yıkanması hijyen gerekliliklerine uygun olarak sağlanmalıdır.
- pivot: Temiz kıyafet ve çamaşır, hijyen gerekliliklerine uygun olarak sağlanmalıdır.
- human (batuhan): pivot
- J1 Gemini (opposite system): round 1: B correctly translates 'беру және жуу' (verilmesi ve yıkanması), which A completely omits. / round 2: B omits the core verbs 'беру және жуу' (provision and washing), which A preserves.
- J2 Groq (judge undecided): round 1: Both preserve requirement equally / round 2: A includes both provision and washing.
- J3 Ollama (judge undecided): round 1: B, 'тура киім-кешекті беру және жуу' дәл және тәртіп бойынша жазылған. / round 2: B daha doğal ve yasal terimlerle ifade edilmiştir.

## LD002335LD

**Human:** direct  |  **J1 Gemini:** pivot  |  **J2 Groq:** direct  |  **J3 Ollama:** review  |  **Council:** review

- KK: Күдікті екендігі немесе оның мемлекет қауіпсіздігіне зиян келтіретін қызметпен шұғылданатындығы негізді дәлелденген адамға егер мүдделі адамның ұлттық саясатқа сәйкес құрылған құзыретті органдарға жүгінуге құқығы болған ретте кемсітушілік деп саналмайды.
- EN: Any measures directed against a person who is reasonably suspected or proven to be engaged in activities that undermine the security of the state shall not be considered discrimination, provided that the person concerned has the right to appeal to a competent authority established in accordance with national practice.
- RU: Любые меры, направленные против лица, в отношении которого имеются обоснованные подозрения или доказано, что оно занимается деятельностью, подрывающей безопасность государства, не считаются дискриминацией при условии, что заинтересованное лицо имеет право обращения в компетентный орган, созданный в соответствии с национальной практикой.
- TR reference: Devletin güvenliğini zayıflatan faaliyetlerde bulunduğundan makul olarak şüphelenilen veya kanıtlanan bir kişiye karşı uygulanan herhangi bir tedbir, ilgili kişinin ulusal uygulamalara uygun olarak kurulmuş bir yetkili makama itiraz etme hakkına sahip olması koşuluyla, ayrımcılık olarak kabul edilmeyecektir. .
- direct: Şüpheli olduğunu veya devlet güvenliğine zarar veren bir faaliyete katıldığını kanıtlayan bir kişi, ilgili kişinin ulusal politikalara uygun olarak kurulan yetkili organlara başvurma hakkı varsa, ayrımcılık olarak kabul edilmez.
- pivot: Devlet güvenliğine zarar veren bir etkinlikte bulunmakla şüphelenilen veya nedeni kanıtlanmış bir kişi, ilgili kişinin ulusal politikaya uygun olarak kurulan yetkili makamlara başvurma hakkı varsa, ayrımcılık yapıcı kabul edilmez.
- human (batuhan): direct
- J1 Gemini (opposite system): round 1: A reverses the voice, making the person the one proving rather than the suspect. / round 2: B reverses the passive meaning, translating "proven to be engaged" as "person who proves".
- J3 Ollama (judge undecided): round 1: B daha iyi ifade edilmiş ve mevcut hakları daha net şekilde yansıtmaktadır / round 2: B daha doğal ve yasal terimlerle ifade edilmiştir.

## LD006621LD

**Human:** direct  |  **J1 Gemini:** review  |  **J2 Groq:** tie  |  **J3 Ollama:** pivot  |  **Council:** review

- KK: Бүгінгі күннің проблемалары және олармен қалай күресетініміз қоғамымыз бен мемлекетіміздің кемелдігі мен тұрақтылығының сынағы болып табылады.
- EN: Today's problems and how we deal with them is a test of the maturity and sustainability of our society and state.
- RU: Сегодняшние проблемы и то, как мы с ними справляемся, – это экзамен на зрелость и устойчивость нашего общества и государства.
- TR reference: Günümüzün sorunları ve bunlarla nasıl başa çıktığımız, toplumumuzun ve devletimizin olgunluğunun ve sürdürülebilirliğinin bir sınavıdır.
- direct: Günümüzün sorunları ve onlarla nasıl mücadele edeceğimiz toplumumuzun ve devletimizin mükemmelliği ve kalıcılığı için bir sınavdır.
- pivot: Günümüzün sorunları ve onlarla nasıl başa çıktığımız toplumumuzun ve devletimizin mükemmelliğinin ve istikrarının bir testidir.
- human (mert): direct
- J1 Gemini (judge undecided): round 1: B captures the future tense / commitment of 'қалай күресетініміз' better ('mücadele edeceğimiz'). / round 2: B correctly translates 'тұрақтылығының' as 'istikrarının', whereas A uses 'kalıcılığı'.
- J2 Groq (judge undecided): round 1: Both preserve meaning equally. / round 2: Both keep meaning.
- J3 Ollama (opposite system): round 1: A, 'toplumumuzun ve devletimizin mükemmelliğinin ve istikrarının bir testidir' ifadesi daha doğal ve terimsel bir ifade şeklidir. / round 2: B, "тест" сөзін қолданып, қоғам мен мемлекеттің кемелдігі мен тұрақтылығын дәл өткізді.

## LD009821LD

**Human:** direct  |  **J1 Gemini:** pivot  |  **J2 Groq:** pivot  |  **J3 Ollama:** pivot  |  **Council:** pivot

- KK: ХЕҰ № 156 Конвенцияға қатысушы мемлекеттердің тізбесі мемлекет, ратификацияланған күні, мәртебесі.
- EN: List of States Parties to ILO Convention No. 156 State, date of ratification, status.
- RU: Перечень государств-участников Конвенции МОТ № 156 государство, дата ратификации, статус.
- TR reference: 156 Sayılı ILO Sözleşmesine Taraf Devletlerin Listesi Devlet, onay tarihi, durumu.
- direct: Dünya Savaşı No 156 Sözleşmesine katılan devletlerin listesi, devlet, ratifikasyon tarihi, statüsü.
- pivot: Birleşmiş Milletler Sözleşmesi No 156'ye Katılan Devletler Listesi Devlet, onay tarihi, statü.
- human (batuhan): direct
- J1 Gemini (opposite system): round 1: A absurdly translates ILO (ХЕҰ) as 'Dünya Savaşı' (World War). B is much closer despite using BM instead of ILO. / round 2: B mistranslates the International Labour Organization (ХЕҰ) as 'Dünya Savaşı' (World War).
- J2 Groq (opposite system): round 1: B correctly names UN Convention; A mislabels as World War. / round 2: A correctly names UN convention; B misstates.
- J3 Ollama (opposite system): round 1: B, 'Birleşmiş Milletler Sözleşmesi No 156' деген қатысты дұрыс түсіндіреді. / round 2: A, 'Birleşmiş Milletler Sözleşmesi' ifadesi daha doğru ve meşru bir terimdir.

## LD012045LD

**Human:** pivot  |  **J1 Gemini:** direct  |  **J2 Groq:** tie  |  **J3 Ollama:** review  |  **Council:** review

- KK: 4-бапқа сәйкес тартыну тоқталғаннан кейін Пактіде кепілдендірілген барлық құқықтар мен бостандықтар толықтай қайтарылуы тиіс.
- EN: On the termination of a derogation pursuant to Article 4 all rights and freedoms protected by the Covenant shall be restored in full.
- RU: После прекращения отступления в соответствии со статьёй 4 все права и свободы гарантируемые Пактом, должны быть полностью восстановлены.
- TR reference: 4. madde uyarınca bir istisnanın sona ermesi durumunda, Sözleşme tarafından korunan tüm hak ve özgürlükler tam olarak iade edilecektir.
- direct: 4 . Maddeye uygun olarak talep sona erdikten sonra, Paktta garanti edilen tüm haklar ve özgürlükler tam olarak iade edilmelidir .
- pivot: 4. maddeye uygun olarak talep sona erdikten sonra, Paktta garanti edilen tüm haklar ve özgürlükler tam olarak geri kazanılır.
- human (zeynep): pivot
- J1 Gemini (opposite system): round 1: A correctly preserves the deontic obligation modality 'қайтарылуы тиіс' (iade edilmelidir), whereas B uses a simple present tense. / round 2: B correctly preserves the mandatory modal 'тиіс' (-melidir), which A turns into an indicative present.
- J2 Groq (judge undecided): round 1: Both miss withdrawal term, replace with 'talep'. / round 2: Both omit withdrawal and modal verb.
- J3 Ollama (judge undecided): round 1: B, 'қайтарылуы тиіс' дұрыс аударған және құқықтық мағынасын сақтаған. / round 2: B, 'iade edilmelidir' daha жақын және құқықтық терминге сәйкес.

## LD014075LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** pivot  |  **J3 Ollama:** direct  |  **Council:** pivot

- KK: Пандемия және дағдарыс жағдайында мемлекеттік басқару жүйесі бар күш-жігерін жұмылдырып жұмыс істеуде.
- EN: In the context of a pandemic and crisis, the current public administration system is operating at full speed.
- RU: В условиях пандемии и кризиса действующая система государственного правления работает на максимальных оборотах.
- TR reference: Pandemi ve kriz ortamında mevcut kamu yönetimi sistemi tüm hızıyla çalışıyor.
- direct: Pandemi ve krize karşısında devlet yönetimi sistemleri güçlerini harekete geçiriyor.
- pivot: Pandemi ve kriz bağlamında kamu yönetimi sistemi çabalarını harekete geçiriyor.
- human (batuhan): pivot
- J3 Ollama (opposite system): round 1: B, 'Pandemi ve krize karşısında devlet yönetimi sistemleri güçlerini harekete geçiriyor' ifadesi daha doğal ve terimsel bir ifade şeklidir. / round 2: A daha doğru ve yasal terimlerle ifade edilmiştir.

## LD014110LD

**Human:** direct  |  **J1 Gemini:** pivot  |  **J2 Groq:** review  |  **J3 Ollama:** pivot  |  **Council:** pivot

- KK: Бірінші – бәрінен бұрын біздің Отанымыз, Тәуелсіз Қазақстан!
- EN: The first is our Motherland, Independent Kazakhstan!
- RU: Первая – это наша Родина, Независимый Казахстан!
- TR reference: Birincisi Anavatanımız Bağımsız Kazakistan!
- direct: İlk Öncelikle Vatanımız, Bağımsız Kazakistan!
- pivot: İlk ve en önemlisi Vatanımız, Bağımsız Kazakistan!
- human (batuhan): direct
- J1 Gemini (opposite system): round 1: B translates 'бәрінен бұрын' naturally as 'en önemlisi' / 'öncelikle', while A contains an awkward capitalization error 'İlk Öncelikle'. / round 2: A is a grammatically correct and natural translation; B lacks punctuation and fluidity.
- J2 Groq (judge undecided): round 1: Captures "first and above all" better / round 2: Both translations keep the same facts and style.
- J3 Ollama (opposite system): round 1: B, 'en önemlisi' daha doğal. / round 2: A, 'İlk ve en önemlisi' деген қатынас құрылымын дұрыс бейнелейді.

## LD022568LD

**Human:** pivot  |  **J1 Gemini:** review  |  **J2 Groq:** review  |  **J3 Ollama:** direct  |  **Council:** review

- KK: Көшпелі кедендік тексеруді жүргізу мерзімі екі айдан аспауға тиіс.
- EN: The time period for the conduct of a field customs inspection shall not exceed two months.
- RU: Срок проведения выездной таможенной проверки не должен превышать два месяца.
- TR reference: Saha gümrük denetiminin yapılma süresi iki ayı geçemez.
- direct: Geçici gümrük kontrolü yürütme süresi iki aydan fazla olmamalıdır.
- pivot: Gümrük denetimi yürütme süresi iki aydan fazla olmamalıdır.
- human (mert): pivot
- J1 Gemini (judge undecided): round 1: A attempts to translate 'Көшпелі' (on-site/mobile), whereas B omits it entirely. / round 2: B translates 'көшпелі' (field/on-site) as 'geçici' (temporary), introducing an incorrect legal term. A omits the adjective but avoids falsehood.
- J2 Groq (judge undecided): round 1: Both omit 'mobile' but convey same time limit. / round 2: A keeps meaning, B adds inaccurate "temporary".
- J3 Ollama (opposite system): round 1: A, 'geçici gümrük kontrolü' ifadesi daha doğru ve hukuki bir ifade sunar. / round 2: B, "түпнұсқа" қысқартмасын дәл өткізді, әсіресе "түпнұсқа" сөзін.

## LD031034LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** review  |  **J3 Ollama:** direct  |  **Council:** review

- KK: Шетелдіктің немесе азаматтығы жоқ адамның заңнамада белгіленген мерзім өткеннен кейін он тәуліктен асатын кезең ішінде кетуден жалтаруынан көрінген, Қазақстан Республикасының халықтың көші-қоны саласындағы заңнамасын бұзуы жиырма бес айлық есептік көрсеткіш мөлшерінде айыппұл салуға не Қазақстан Республикасының шегінен тысқары жерге әкімшілік жолмен шығарып жіберуге алып келеді.
- EN: Violation by a foreigner or stateless person of the legislation of the Republic of Kazakhstan in the field of population migration, expressed in evasion from departure for a period exceeding ten days after the expiration of the period established by law, shall entail a fine in amount of twenty-five monthly calculation indices or administrative expulsion from the Republic of Kazakhstan.
- RU: Нарушение иностранцем или лицом без гражданства законодательства Республики Казахстан в области миграции населения, выразившееся в уклонении от выезда в течение периода, превышающего десять суток после истечения установленного законодательством срока, влечёт штраф в размере двадцати пяти месячных расчётных показателей либо административное выдворение за пределы Республики Казахстан.
- TR reference: Nüfus göçü alanında yabancı veya vatansız bir kişi tarafından Kazakistan Cumhuriyeti mevzuatının ihlali, kanunla belirlenen sürenin bitiminden sonra on günü aşan bir süre için ülkeden ayrılmaktan kaçınma şeklinde ifade edilirse, yirmi beş aylık hesaplama endeksleri veya Kazakistan Cumhuriyeti'nden idari olarak sınır dışı edilme.
- direct: Yabancı veya vatandaşlığı olmayan bir kişinin, kanunla belirlenen süre bittikten sonra on günden fazla bir süre içinde kaçaklıktan kaçınması, Kazakistan'ın nüfus göçü alanındaki kanununu ihlal etmesi, yirmi beş aylık rakamlı bir para cezasına veya Kazakistan'ın sınır dışı ülkelerine idare yoluyla çıkarılmasına yol açar.
- pivot: Nüfusun göçü alanındaki Kazakistan Cumhuriyeti mevzuatının ihlali, bir yabancının veya vatandaşı olmayan kişinin mevzuatla belirlenen sürenin sona ermesinden sonraki on günden fazla bir süre içinde ayrılmaktan kaçınmasıyla ortaya çıkar, yirmi beş aylık muhasebe rakamında para cezasına veya Kazakistan Cumhuriyeti sınırlarının dışında idari yolla sınır dışına çıkarılmasına yol açar.
- human (mert): pivot
- J2 Groq (judge undecided): round 1: A correctly conveys fine or expulsion / round 2: Both distort key facts about penalties and expulsion.
- J3 Ollama (opposite system): round 1: B daha doğal ve daha iyi ifade eder. / round 2: A, заңнаманың жаңа редакциясын дұрыс бейнелейді және тарихи мәліметтер дұрыс қойылған.

## LD034491LD

**Human:** pivot  |  **J1 Gemini:** direct  |  **J2 Groq:** direct  |  **J3 Ollama:** review  |  **Council:** direct

- KK: Қазақстан Республикасының заңдарында көзделген жағдайларда, қаржы ұйымына, сондай-ақ банк конгломератына бас ұйым ретінде кіретін және қаржы ұйымы болып табылмайтын ұйымға қатысты олар қайта құрылымдауды жүргізген кезде талап қоюды қамтамасыз ету шараларын қолдануға жол берілмейді.
- EN: It is not allowed to take measures to secure the claim in relation to the financial organization, as well as an organization that is a part of a banking conglomerate as a parent organization and is not a financial organization, when they carry out restructuring in cases provided by the laws of the Republic of Kazakhstan.
- RU: Не допускается принятие мер к обеспечению иска в отношении финансовой организации, а также организации, входящей в банковский конгломерат в качестве родительской организации и не являющейся финансовой организацией, при проведении ими реструктуризации в случаях, предусмотренных законами Республики Казахстан.
- TR reference: Finansal bir kuruluşa, ayrıca bir banka konglomeratına ana kuruluş olarak giren ve finansal bir kuruluş olmayan bir kuruluşa karşı, bunların yeniden yapılandırmalarını gerçekleştirirken, talep temin etme tedbirlerinin alınmasına , Kazakistan Cumhuriyeti kanunlarında öngörülen durumlarda izin verilmez .
- direct: Kazakistan Cumhuriyeti kanunlarında belirtilen durumlarda, finansal organizasyona, ayrıca banka konglomeresi'ne ana organizasyon olarak giren ve finansal organizasyon olmayan organizasyona karşı yeniden yapılandırma yaptıkları zaman talep sağlama önlemleri uygulanmasına izin verilmez.
- pivot: Kazakistan Cumhuriyeti kanunlarında belirtilen durumlarda , yeniden yapılandırma yaptıkları zaman davacının bir finansal organizasyona , ayrıca banka konglomeratının bir parçası olan ve bir finansal organizasyona ait olmayan bir organizasyona karşı davasının güvence altına alınması için önlemler uygulamaya izin verilmez .
- human (zeynep): pivot
- J1 Gemini (opposite system): round 1: B correctly translates 'бас ұйым ретінде кіретін', whereas A introduces extraneous text ('davacının ... davasının') and distorts the meaning. / round 2: A correctly translates "қаржы ұйымы болып табылмайтын", whereas B mistranslates it as not belonging to a financial organisation.
- J2 Groq (opposite system): round 1: More complete inclusion of parent organization clause. / round 2: A clearer legal phrasing preserving facts.
- J3 Ollama (judge undecided): round 1: B, 'banka konglomeratı' ve 'ana organizasyon' daha жақсы жасайды. / round 2: B, 'davacının bir finansal organizasyona' ifadesi daha doğru ve yasal bağlamda daha uygun.

## LD035227LD

**Human:** direct  |  **J1 Gemini:** direct  |  **J2 Groq:** review  |  **J3 Ollama:** pivot  |  **Council:** review

- KK: Осындай блоктар шегінде бұл блоктар осы Кодекстің 25-бабының 1-тармағында көзделген аумақтар мен объектілерді қозғайтын бөлікте жер қойнауын пайдалану жөніндегі операцияларды жүргізуге тыйым салу қолданылады.
- EN: Within such blocks, the prohibition on carrying out subsoil use operations shall be applied to the extent that these blocks affect the territories and objects provided for in paragraph 1 of Article 25 of this Code.
- RU: В пределах таких блоков применяется запрет на проведение операций по недропользованию в той части, в которой данные блоки затрагивают территории и объекты, предусмотренные пунктом 1 статьи 25 настоящего Кодекса.
- TR reference: Bu tür bloklar içerisinde, toprak altı kullanım işlemlerinin yürütülmesi yasağı, bu blokların bu Kanunun 25'inci maddesinin 1'inci paragrafında öngörülen bölgeleri ve nesneleri etkilemesi ölçüsünde uygulanacaktır.
- direct: Bu tür bloklar içinde, bu bloklar, bu Kodeks'in 25-ci maddesinin 1-ci maddesinde belirtilen toprakları ve nesneleri etkileyen bölümlerde yeraltı kullanımı operasyonlarının yürütülmesinin yasaklanması uygulanır.
- pivot: Bu blokların sınırları içinde, bu Kodeksin 25. maddesinin 1. paragrafında belirtilen toprakların ve bu blokların etkilendiği nesnelerin yeraltında yeraltı kullanımı faaliyetlerinin yürütülmesinin yasaklanması uygulanır.
- human (mert): direct
- J2 Groq (judge undecided): round 1: A more clearly reflects the prohibited area provision. / round 2: A clearer preservation of prohibition wording.
- J3 Ollama (opposite system): round 1: B, 'Осындай блоктар шегінде' дәл анықты, A 'Осындай блоктар шегінде' дәл анықты емес. / round 2: A daha doğru ve hukuki dilde ifade edilmiştir.

## LD041145LD

**Human:** direct  |  **J1 Gemini:** review  |  **J2 Groq:** review  |  **J3 Ollama:** pivot  |  **Council:** review

- KK: Бұл арқылы тұрақты кері байланыс орнығып, мемлекеттік саясаттың нақты шаралары мен нәтижелері қызу талқыланып, жұртшылыққа түсіндіріледі.
- EN: This will ensure that there is constant feedback and that specific public policy measures and results are actively discussed and explained to the public.
- RU: Благодаря этому будет налажена постоянная обратная связь, активно обсуждаются и разъясняются общественности конкретные меры и результаты государственной политики.
- TR reference: Bu, sürekli geri bildirimin olmasını ve belirli kamu politikası önlemlerinin ve sonuçlarının aktif olarak tartışılmasını ve kamuoyuna açıklanmasını sağlayacaktır.
- direct: Dolayısıyla, sürekli bir geri bağlantı kurulacak ve devlet politikasının gerçek tedbirleri ve sonuçları açıkça tartışılacak ve halka açıklanacak.
- pivot: Bu şekilde, istikrarlı bir geri bildirim oluşturulur ve devlet politikasının konkret önlemleri ve sonuçları sıcak bir şekilde tartışılır ve halka açıklanır.
- human (zeynep): direct
- J1 Gemini (judge undecided): round 1: A preserves the tense and correctly translates 'кері байланыс' as 'geri bildirim', whereas B mistranslates it as 'geri bağlantı' and changes tense. / round 2: B is filled with unadapted Russian calques ('konkret', 'sıcak bir şekilde'), whereas A provides much more natural Turkish.
- J2 Groq (judge undecided): round 1: Matches present tense and feedback description / round 2: A uses more formal legal style.
- J3 Ollama (opposite system): round 1: A daha doğal ve daha iyi ifade eder. / round 2: B, 'istikrarlı' және 'sıcak' сөздерімен жақын және құқықтық терминдерді дұрыс түсіндіреді.

## LD041394LD

**Human:** pivot  |  **J1 Gemini:** review  |  **J2 Groq:** review  |  **J3 Ollama:** direct  |  **Council:** review

- KK: Үкіметке әкімдермен бірге осы мақсаттарға қажетті шығындарды анықтауды, жұмысты қаржыландыруды ғана емес, бюджеттен бөлінген әрбір теңгенің игерілуін барынша қатаң бақылауды қамтамасыз етуді тапсырамын.
- EN: I order the government, together with the Akims, to determine the necessary costs for these purposes, to ensure not only the financing of work, but also the strictest control over the use of each tenge allocated from the budget.
- RU: Правительству совместно с акимами поручаю определить необходимые затраты на эти цели, обеспечить не только финансирование работ, но и жесточайший контроль за использованием каждого тенге, выделенного из бюджета.
- TR reference: Hükümete, Akim'lerle birlikte, sadece işin finansmanını değil, aynı zamanda bütçeden tahsis edilen her tengenin kullanımı üzerinde en sıkı kontrolü sağlamak için bu amaçlar için gerekli maliyetleri belirlemesini emrediyorum.
- direct: Hükümetin bu amaçlar için gerekli maliyetleri belirlemesini, sadece işlerini finanse etmesini değil, aynı zamanda bütçeden ayrılmış her tengeyi elde etmesini de en sıkı şekilde kontrol etmesini emrediyorum.
- pivot: Hükümet'e, yöneticilerle birlikte, bu amaçla gerekli harcamaları belirlemesini, sadece çalışmaların finanse edilmesi için değil, aynı zamanda bütçeden ayrılan her tenge'nin tahsis edilmesinin en sıkı şekilde kontrol edilmesini tavsiye ediyorum.
- human (mert): pivot
- J1 Gemini (judge undecided): round 1: A misses 'әкімдермен бірге' (yöneticilerle birlikte). / round 2: Both fail to accurately translate 'тапсырамын' (talimat veriyorum/görevlendiriyorum) and 'игерілуін' (kullanımını/özümsenmesini).
- J2 Groq (judge undecided): round 1: A retains imperative tone despite minor wording issue. / round 2: A better preserves the control over utilization of each tenge.
- J3 Ollama (opposite system): round 1: A қаржыландыру және бақылау туралы ұғымды дұрыс бейнелейді. / round 2: B, 'emrediyorum' ile daha жақын, құқықтық әрекетті дәл көрсетеді.

## LD049825LD

**Human:** pivot  |  **J1 Gemini:** direct  |  **J2 Groq:** review  |  **J3 Ollama:** direct  |  **Council:** direct

- KK: Өкіметтің құзыретті органы осындай ұйымдары бар уәкілетті органдармен консультациялар өткізгеннен кейін, бұл қажетті деп тапқан жағдайда, осы Конвенциямен көзделген рәсімдерді жүзеге асыру туралы жыл сайын баяндама шығарады.
- EN: When this is considered appropriate after consultation with the representative organisations, where such organisations exist, the competent authority shall issue an annual report on the working of the procedures provided for in this Convention.
- RU: Компетентный орган власти выпускает ежегодный доклад об осуществлении процедур, предусмотренных настоящей Конвенцией, когда это будет сочтено необходимым после консультации с представительными организациями, где такие организации существуют.
- TR reference: Temsilci kuruluşlar (varsa) ile istişarede bulunulduktan sonra bunun uygun görülmesi halinde, yetkili makam bu Sözleşmede öngörülen prosedürlerin işleyişine ilişkin yıllık bir rapor yayınlayacaktır.
- direct: Yetkili hükümet organı, bu tür örgütlere sahip yetkili organlarla görüşmelerden sonra, bunu gerekli gördüğü takdirde, bu Sözleşme ile öngörülen prosedürlerin uygulanması hakkında her yıl bir rapor çıkarır.
- pivot: Hükümet'in yetkili organı, bu örgütlerle ilgili yetkili organlarla görüşünce, gerekli gördüğü takdirde bu Sözleşmede öngörülen prosedürlerin uygulanması hakkında yıllık bir rapor çıkarır.
- human (zeynep): pivot
- J1 Gemini (opposite system): round 1: A correctly translates 'өткізгеннен кейін' ('görüşmelerden sonra') and better preserves the structure of the source sentence. / round 2: B translates the temporal clause and modifiers much more accurately and fully than A.
- J2 Groq (judge undecided): round 1: Both preserve facts and style equally. / round 2: More faithful to consultation and reporting.
- J3 Ollama (opposite system): round 1: A, 'ұйымдары бар уәкілетті органдармен консультациялар өткізгеннен кейін' дәл және тәртіп бойынша жазылған. / round 2: B, 'yetkili hükümet organı' деген әдеттегі сөз тіркесін қолданады, 'hükümet'in yetkili organı' әдеттегі сөз тіркесін қолданбайды.

## LD051679LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** direct  |  **J3 Ollama:** pivot  |  **Council:** pivot

- KK: Біріккен Ұлттар Ұйымының әртүрлі контексте құқық бұзған әйелдердің жағдайына көңіл аударуға аса нақты қажеттілігін атады.
- EN: The specific requirements for addressing the situation of women offenders have been emphasized at the United Nations in various contexts.
- RU: Организация Объединённых Наций в различных контекстах особо отмечала конкретную необходимость привлечения внимания к положению женщин-правонарушителей.
- TR reference: Kadın suçluların durumunun ele alınmasına yönelik özel gereklilikler Birleşmiş Milletler'de çeşitli bağlamlarda vurgulanmıştır.
- direct: Birleşmiş Milletler'in çeşitli bağlamlarda kadınların haklarını ihlal ettiği durumlara özel olarak dikkat çekmesi gerektiğine dikkat çekti.
- pivot: O, Birleşmiş Milletlerin farklı bağlamlarda kadın ihlalçilerinin durumuna özel bir dikkat çekmesi gerekliliğini vurguladı.
- human (mert): pivot
- J2 Groq (opposite system): round 1: Accurately refers to women whose rights were violated. / round 2: A keeps the UN focus; B misstates 'women violators'.

## LD054219LD

**Human:** pivot  |  **J1 Gemini:** review  |  **J2 Groq:** review  |  **J3 Ollama:** direct  |  **Council:** review

- KK: Задында экономикалық және, ең әуелі, жер мен су қатынастары реформаларын байыбына жеткізу шарт.
- EN: It is necessary to bring the reform of economic and, above all, land and water relations to their logical conclusion.
- RU: Необходимо довести до логического конца реформу экономических, и прежде всего земельных и водных, отношений.
- TR reference: Ekonomik ve her şeyden önce toprak ve su ilişkilerindeki reformu mantıksal sonucuna ulaştırmak gerekiyor.
- direct: Zavodda ekonomik ve en önemlisi arazi ve su ilişkileri reformlarının zenginleştirilmesi gerekmektedir.
- pivot: Ekonomik reformlar ve özellikle toprak ve su reformlarını zenginlere getirmek gereklidir.
- human (batuhan): pivot
- J1 Gemini (judge undecided): round 1: Both models completely hallucinate on false cognates: A translates 'Задында' as 'Zavodda', and B translates 'байыбына' as 'zenginlere'. / round 2: Both translations severely hallucinate lexical items ('Задында' as 'zavodda', 'байыбына' as 'zenginlere/zenginleştirilmesi').
- J2 Groq (judge undecided): round 1: Avoids incorrect 'factory' term, closer to intent / round 2: Both translations distort original ambiguous content.
- J3 Ollama (opposite system): round 1: A, "жер мен су қатынастары реформаларын" дұрыс аударған. / round 2: B, 'zenginleştirilmesi' ifadesi tələbənin əhəmiyyətini daha yaxşı saxlayır.

## LD059865LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** pivot  |  **J3 Ollama:** direct  |  **Council:** pivot

- KK: Жасыратыны жоқ, көптеген шенеуніктер мемлекеттің жаңа рөлі енді халық үшін шешім қабылдау емес екенін әлі де түсінбейді.
- EN: It is no secret that many officials do not yet realise that the new role of the state is no longer to make decisions for people.
- RU: Не секрет, что многие чиновники ещё не понимают, что новая роль государства заключается теперь не в том, чтобы принимать решения за людей.
- TR reference: Pek çok yetkilinin, devletin yeni rolünün artık insanlar adına karar vermek olmadığının henüz farkına varmadığı bir sır değil.
- direct: Ve bu açıkça görülüyor ki, birçok lider hala devletin yeni rolünün artık halkın kararı vermemesi olduğunu anlamıyor.
- pivot: Birçok siyasetçinin hala devletin yeni rolünün artık halk için karar vermek olmadığını fark etmemesi bir sır değil.
- human (zeynep): pivot
- J3 Ollama (opposite system): round 1: B, 'жасыратыны жоқ, көптеген шенеуніктер мемлекеттің жаңа рөлі енді халық үшін шешім қабылдау емес екенін әлі де түсінбейді' деген құқықтық терминді дәл өзгерте алады. / round 2: A daha doğal ve doğru ifade eder, 'halk için karar vermemesi' daha net.

## LD063069LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** review  |  **J3 Ollama:** direct  |  **Council:** review

- KK: Жалпы жауапкершілік, жаһандық ынтымақтастық: COVID-19 әлеуметтік-экономикалық салдарына жауап беру, Наурыз 2020 жыл.
- EN: Shared Responsibility, Global Solidarity: Responding to The Socio-Economic Impacts Of Covid-19 March 2020.
- RU: Общая ответственность, глобальная солидарность: реагирование на социально-экономические последствия COVID-19, март 2020 год.
- TR reference: Ortak Sorumluluk, Küresel Dayanışma: Kovid-19'un Sosyo-Ekonomik Etkilerine Yanıt Vermek Mart 2020.
- direct: Toplu sorumluluk, küresel işbirliği: COVID-19'un sosyal-ekonomik etkilerine cevap vermek, Mart 2020 yılı.
- pivot: Genel sorumluluk, küresel işbirliği: COVID-19'un sosyal-ekonomik etkilerine cevap vermek, Mart 2020.
- human (mert): pivot
- J2 Groq (judge undecided): round 1: Both preserve title and date correctly. / round 2: A correctly translates "Жалпы" as "Genel".
- J3 Ollama (opposite system): round 1: A, "Наурыз 2020 жыл" деген тарихты дұрыс аударған. / round 2: B, 'toplu sorumluluk' ifadesi daha uygun ve hukuki dilde ifade edilmiştir.

## LD063849LD

**Human:** direct  |  **J1 Gemini:** pivot  |  **J2 Groq:** review  |  **J3 Ollama:** review  |  **Council:** review

- KK: Мұндағы басты міндет – ақша-несие саясатының ынталандырушы рөлін қалыпқа келтіру және экономиканы қаржыландыруға жекеменшік капитал тарту.
- EN: The key objective here is restoration of the monetary policy incentive role and involvement of private capital in financing the economy.
- RU: Ключевой задачей здесь является восстановление стимулирующей роли денежно-кредитной политики и привлечение частного капитала в финансирование экономики.
- TR reference: Buradaki temel amaç, para politikasının teşvik edici rolünün yeniden tesis edilmesi ve özel sermayenin ekonominin finansmanına dahil edilmesidir.
- direct: Burada başlıca görev para-kredit politikasının teşvikçi rolünü düzeltmek ve ekonomiyi finanse etmek için özel sermaye çekmek.
- pivot: Burada ana görev, para politikasının teşvik rolünü normalleştirmek ve ekonomiyi finanse etmek için özel sermayeyi çekmek.
- human (gorkem): direct
- human (zeynep): direct
- J1 Gemini (opposite system): round 1: B uses the non-Turkish borrowing 'kredit' and is less natural than A's standard financial terminology. / round 2: B is more natural Turkish; A uses Russian-influenced 'para-kredit politikasının' and 'teşvikçi'.
- J2 Groq (judge undecided): round 1: Both render the main task similarly. / round 2: Accurately renders normalizing incentive role and attracting private capital.
- J3 Ollama (judge undecided): round 1: B, 'ақша-несие саясатының ынталандырушы рөлін' деген құның қатысуын дәл аударған. / round 2: B, әдеттегі сөз тіркесін қолданады, ал A, әдеттегі сөз тіркесін қолданбайды.

## LD063869LD

**Human:** direct  |  **J1 Gemini:** pivot  |  **J2 Groq:** pivot  |  **J3 Ollama:** pivot  |  **Council:** pivot

- KK: Президент Әкімшілігі мен Үкіметтің бүкіл құрамының, барлық деңгейдегі әкімдердің жұмысы барлық осы міндеттерді орындауға бағытталуға тиіс.
- EN: The President's Administration and the Government have to work to enable the achievement of all of these objectives.
- RU: Работа Администрации Президента и всего состава Правительства, акиматов всех уровней должна быть направлена на выполнение всех этих задач.
- TR reference: Cumhurbaşkanlığı Yönetimi ve Hükümetin tüm bu hedeflerin gerçekleşmesini sağlamak için çalışması gerekiyor.
- direct: Tüm Hükümet ve Hükümetin tüm üyeleri, tüm düzeylerin yöneticileri bu görevlerin yerine getirilmesine yöneltilmelidir.
- pivot: Başkan İdaresinin ve tüm Hükümet kompozisyonunun, her seviyedeki yöneticilerin çalışmaları tüm bu görevlerin yerine getirilmesi için yönlendirilmelidir.
- human (zeynep): direct
- J1 Gemini (opposite system): round 1: A omits 'Президент Әкімшілігі' (Presidential Administration), while B includes it. / round 2: B completely omits 'Президент Әкімшілігі' (Presidential Administration).
- J2 Groq (opposite system): round 1: B includes President Administration as source. / round 2: Preserves all parties and obligation; B omits President Administration.
- J3 Ollama (opposite system): round 1: B, 'başkan idaresi' ve 'hükümet' kavramlarını daha doğru bir şekilde yansıtmaktadır. / round 2: A, "Баспенді әкімшілігі" қысқартмасын дәл өткізді, әсіресе "бағытталуға тиіс" сөзін.

## LD068935LD

**Human:** pivot  |  **J1 Gemini:** review  |  **J2 Groq:** review  |  **J3 Ollama:** direct  |  **Council:** review

- KK: Бірақ қойылатын талап та күшеюге тиіс.
- EN: Demand, however, should also be tightened.
- RU: Однако должен быть ужесточён и спрос.
- TR reference: Ancak talebin de sıkılaştırılması gerekiyor.
- direct: Ancak talepler daha da güçlenmelidir.
- pivot: Ama talep de daha güçlü olmalı.
- human (batuhan): pivot
- J1 Gemini (judge undecided): round 1: Both are acceptable translations of the short sentence. / round 2: B accurately reflects the emphatic particle 'та' ('talep de').
- J2 Groq (judge undecided): round 1: Both convey required increase. / round 2: More precise legal phrasing for requirement increase.
- J3 Ollama (opposite system): round 1: B, 'talepler daha da güçlenmelidir' daha doğal. / round 2: A daha doğal ve hukuki dilde ifade edilmiştir.

## LD069467LD

**Human:** pivot  |  **J1 Gemini:** review  |  **J2 Groq:** direct  |  **J3 Ollama:** review  |  **Council:** review

- KK: Елде жыныстық ерекшелігі бойынша кемсітушілікке жол бермеу және іс жүзінде гендерлік теңдік пен әйелдерге ерлермен тең мүмкіндіктерді қамтамасыз етуді тапсырамын.
- EN: Prevent gender discrimination and work to provide the gender equality and equal opportunities for women and men.
- RU: Не допускать в стране дискриминации по половому признаку и на практике обеспечить гендерное равноправие и равные возможности женщинам наряду с мужчинами.
- TR reference: Cinsiyet ayrımcılığını önleyin ve kadın-erkek eşitliğinin ve fırsat eşitliğinin sağlanması için çalışın.
- direct: Bu ülkede cinsiyet ayrımcılığına izin vermemizi ve kadınlara erkeklerle eşit fırsatlar sunmayı emrediyorum.
- pivot: Ülkemizde cinsiyet kimliği temelinde ayrımcılık olmasın ve kadınlara erkeklerle aynı fırsatlar verilmesini sağlamak istiyorum.
- human (gorkem): pivot
- J1 Gemini (judge undecided): round 1: B incorrectly changes the imperative instruction 'тапсырамын' (emrediyorum/talimat veriyorum) to 'sağlamak istiyorum' and distorts the sentence structure. / round 2: B completely reverses the prohibition into permission ('ayrımcılığına izin vermemizi'), which is a critical error.
- J2 Groq (opposite system): round 1: Stronger imperative matching source / round 2: B matches the imperative tone of "order".
- J3 Ollama (judge undecided): round 1: B, 'жыныстық ерекшелігі бойынша кемсітушілікке жол бермеу' деген құның қатысуын дәл аударған. / round 2: B, 'emrediyorum' деген сөз тіркесімен құқықтық қатынас құрылымын дұрыс бейнелейді.

## LD070100LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** direct  |  **J3 Ollama:** direct  |  **Council:** direct

- KK: Бұл орайда, өнеркәсіптің жалпы көлемінде өңдеуші сектордың үлесі 40 проценттен асып түсті.
- EN: At the same time, the share of manufacturing in total industry exceeded 40 per cent.
- RU: При этом доля обрабатывающей отрасли в общем объёме промышленности превысила 40 процентов.
- TR reference: Aynı zamanda imalatın toplam sanayi içindeki payı da yüzde 40'ı aştı.
- direct: Bununla birlikte, işleme sektörünün toplam endüstri kapsamında payı yüzde 40'dan fazla artmıştır.
- pivot: Aynı zamanda, üretim sektörünün toplam sanayi hacminde payı yüzde 40'dan fazla artmıştır.
- human (gorkem): pivot
- human (zeynep): pivot
- J2 Groq (opposite system): round 1: A uses correct sector term; B changes sector. / round 2: Correctly refers to processing sector share.
- J3 Ollama (opposite system): round 1: A, 'işleme sektörü' ifadesi daha doğru ve yasal metinlerde sıklıkla kullanılır. / round 2: B, 'işleme sektörü' ifadesi daha doğal ve mevcut dilde daha yaygındır.

## LD074672LD

**Human:** direct  |  **J1 Gemini:** pivot  |  **J2 Groq:** review  |  **J3 Ollama:** direct  |  **Council:** review

- KK: Бас хатшы әрбір осындай хабарлама туралы және осындайды алған күні туралы Конвенцияға қатысушы барлық басқа мемлекеттерге хабарлайды.
- EN: The Secretary-General shall notify all other Parties of each such notice and the date of the receipt thereof.
- RU: Генеральный Секретарь сообщает всем другим участникам Конвенции о каждом таком уведомлении и о дне получения такового.
- TR reference: Genel Sekreter bu tür bildirimlerin her birini ve bunların alınma tarihini diğer tüm Taraflara bildirecektir.
- direct: Genel Sekreter, bu tür bildirimlerin her biri ve bu bildirimlerin aldıkları tarih hakkında Sözleşmeye katılan diğer tüm devletleri bilgilendirir.
- pivot: Genel Sekreter, bu bildirimlerin her biri ve alınan tarih hakkında Sözleşmeye katılan diğer tüm Devletleri bilgilendirir.
- human (gorkem): direct
- J1 Gemini (opposite system): round 1: B provides a grammatically correct and natural translation; A has an awkward phrasing 'bu bildirimlerin aldıkları tarih'. / round 2: A uses the correct passive participle "alınan tarih", whereas B uses the ungrammatical "aldıkları tarih".
- J2 Groq (judge undecided): round 1: A includes all required parties and dates accurately. / round 2: Both convey notification and date to other states.

## LD076691LD

**Human:** pivot  |  **J1 Gemini:** direct  |  **J2 Groq:** tie  |  **J3 Ollama:** direct  |  **Council:** direct

- KK: Осыған орай, ұлттың 2050 жылға дейінгі жаңа саяси бағытының жобасын ұсынамын.
- EN: Considering all of this, I offer a draft of a new political direction for the nation until 2050.
- RU: Исходя из всего этого, я предлагаю проект Нового политического курса нации до 2050 года.
- TR reference: Bütün bunları göz önünde bulundurarak milletin 2050 yılına kadar yeni bir siyasi yönelim taslağını sunuyorum.
- direct: Bu nedenle, milletin 2050 yılına kadar yeni bir politik yönü projesini öneriyorum.
- pivot: Bu konuda, 2050 yılına kadar ülkenin yeni bir siyasi yönü projesini öneriyorum.
- human (zeynep): pivot
- J1 Gemini (opposite system): round 1: A translates 'ұлттың' accurately as 'milletin' (B says 'ülkenin') and better renders 'Осыған орай'. / round 2: B translates 'ұлттың' accurately as 'milletin' and renders 'Осыған орай' correctly.
- J2 Groq (judge undecided): round 1: Both convey proposal equally / round 2: Both keep facts, equally natural.
- J3 Ollama (opposite system): round 1: A, 'milletin' үшін дұрыс қолданылды, B-де 'ülke' қате қолданылды. / round 2: B, milletin yeni siyasi yönü ifadesini daha doğru yansıtır.

## LD012890LD

**Human:** tie  |  **J1 Gemini:** review  |  **J2 Groq:** pivot  |  **J3 Ollama:** pivot  |  **Council:** pivot

- KK: Осы баптың 1-тармағында көзделген салықтық міндеттемелерді "Астана" халықаралық қаржы орталығы туралы" Қазақстан Республикасы Конституциялық заңының 6-бабы 2-тармағының шарттарына сәйкес келетін салық төлеушілер орындамайды.
- EN: Tax obligations provided for by paragraph 1 of this article may not be fulfilled by taxpayers that meet the conditions of paragraph 2 of Article 6 of the Constitutional Law of the Republic of Kazakhstan On the Astana International Financial Center.
- RU: Не исполняют налоговые обязательства, предусмотренные пунктом 1 настоящей статьи, налогоплательщики, соответствующие условиям пункта 2 статьи 6 Конституционного закона Республики Казахстан "О Международном финансовом центре "Астана".
- TR reference: Bu maddenin 1. fıkrasında öngörülen vergi yükümlülükleri, Kazakistan Cumhuriyeti Astana Uluslararası Finans Merkezine İlişkin Anayasa Kanununun 6. maddesinin 2. fıkrasındaki koşulları sağlayan vergi mükellefleri tarafından yerine getirilemeyebilir.
- direct: Bu maddenin 1. noktasında belirtilen vergi yükümlülükleri , "Astana" Uluslararası Finansal Merkezi Hakkında "Kazakistan Cumhuriyeti Anayasası Kanunu'nun 6. maddesinin 2. noktasının şartlarına uygun olan vergi mükellefleri tarafından yerine getirilmez .
- pivot: Bu maddenin 1. paragrafında belirtilen vergi yükümlülükleri, "Astana" Uluslararası Finansal Merkezi hakkındaki Kazakistan Cumhuriyeti Anayasası Kanununun 6. maddesinin 2. noktasının şartlarını yerine getiren vergi mükellefleri tarafından yerine getirilmez.
- human (gorkem): tie — İkisi de numaraları ve olumsuzluğu koruyor, anlam aynı; ikisi de 'yerine getirilmeyebilir'i 'yerine getirilmez' yapmış.
- J1 Gemini (tie vs review): round 1: A correctly translates 'сәйкес келетін' as 'uygun olan', whereas B translates it as 'şartlarını yerine getiren'. / round 2: A is cleanly punctuated and uses proper terminology, while B has severe punctuation and spacing defects.
- J2 Groq (human undecided): round 1: More natural legal phrasing / round 2: A correctly references paragraph 1.
- J3 Ollama (human undecided): round 1: B, 'mükellefleri tarafından yerine getirilmez' ifadesiyle daha doğal bir ifade sunar. / round 2: A daha doğru ve hukuki dilde ifade edilmiştir.

## LD017192LD

**Human:** review  |  **J1 Gemini:** pivot  |  **J2 Groq:** review  |  **J3 Ollama:** review  |  **Council:** review

- KK: Қылмыстық санкциялардың немесе тиісті тәртіптік шаралардың ықпалымен өздеріне таныс өндірістік немесе коммерциялық құпияларды немесе өз функцияларын жүзеге асырған кезде өзіне белгілі болған өндірістік процестерді, оларды тіпті қызметтен кеткеннен кейін де жария етпеу міндеттеледі.
- EN: It is incumbent upon them, under threat of criminal sanctions or appropriate disciplinary measures, not to divulge, even after leaving office, industrial or commercial secrets or production processes with which they may have become acquainted in the exercise of their functions.
- RU: Вменяется в обязанность, под угрозой уголовных санкций или соответствующих дисциплинарных мер, не разглашать, даже после ухода с должности, производственных или коммерческих тайн или же производственных процессов, с которыми они могли ознакомиться при осуществлении своих функций.
- TR reference: Cezai yaptırımlar veya uygun disiplin önlemleri tehdidi altında, görevden ayrıldıktan sonra bile, görevlerini yerine getirirken öğrenmiş olabilecekleri endüstriyel veya ticari sırları veya üretim süreçlerini ifşa etmemekle yükümlüdürler.
- direct: Cinayet cezaları veya uygun disiplinli önlemlerin etkisiyle kendilerine tanıdık gelen üretim veya ticari sırları veya kendi işlevlerini gerçekleştirirken kendisine bilinen üretim süreçlerini, hatta görevden ayrıldıktan sonra da açıklamamak zorundadırlar.
- pivot: Ceza cezalarının veya uygun disiplin tedbirlerinin etkisi altında, emekli olduktan sonra bile, iş veya ticari sırları veya görevlerini yerine getirirken bildikleri üretim süreçlerini açıklamamak zorundadırlar.
- human (gorkem): review — İkisi farklı yerlerde yanlış: A 'cezai'yi 'cinayet' yapmış, B 'görevden ayrılmayı' 'emeklilik'e daraltmış.
- J1 Gemini (human undecided): round 1: A mistranslates 'Қылмыстық санкциялардың' (criminal sanctions) as 'Cinayet cezaları' (murder penalties). / round 2: B translates criminal sanctions ('қылмыстық') as murder penalties ('cinayet cezaları'). A is far more accurate.

## LD029628LD

**Human:** tie  |  **J1 Gemini:** pivot  |  **J2 Groq:** tie  |  **J3 Ollama:** review  |  **Council:** review

- KK: Бәсекеге қабілетсіздік пен импорттан арыла алмай отыруымыздың себебі де осында.
- EN: Hence our low-level competitiveness and the dominance of imports.
- RU: Отсюда низкая конкурентоспособность и засилье импорта.
- TR reference: Rekabet gücümüzün düşük olması ve ithalatın hakim olması bundan kaynaklanmaktadır.
- direct: Bu yüzden rekabetçi olmaktan ve ithalattan kurtulamıyoruz.
- pivot: Bu yüzden rekabetçi değiliz ve ithalatlardan kurtulmuyoruz.
- human (zeynep): tie — Neither is fully accurate, but equally close.
- J1 Gemini (human undecided): round 1: A completely reverses the meaning by translating 'бәсекеге қабілетсіздік' as 'rekabetçi olmaktan kurtulamıyoruz'. / round 2: B reverses the meaning by translating lack of competitiveness as 'rekabetçi olmaktan kurtulamıyoruz' (inability to stop being competitive).
- J3 Ollama (tie vs review): round 1: B, 'бәсекеге қабілетсіздік пен импорттан арыла алмай отыруымыздың' ifadesini daha doğal bir şekilde aktarır. / round 2: B, neden-sonuç ilişkisini daha iyi yansıtır.

## LD038275LD

**Human:** review  |  **J1 Gemini:** direct  |  **J2 Groq:** direct  |  **J3 Ollama:** direct  |  **Council:** direct

- KK: осы Кодекстің 8-бабына сәйкес тыйым салулар мен шектеулерді сақтау тауарларды кеден қоймасы кедендік рәсімімен орналастыру шарттары болып табылады.
- EN: The conditions for placement of goods under the customs procedure of customs warehouse shall be compliance with prohibitions and restrictions in accordance with Article 8 of this Code.
- RU: Условиями помещения товаров под таможенную процедуру таможенного склада являются соблюдение запретов и ограничений в соответствии со статьёй 8 настоящего Кодекса.
- TR reference: Gümrük antrepolarında gümrük rejimi kapsamında eşyanın yerleştirilme şartları, bu Kanunun 8 inci maddesinde belirtilen yasak ve kısıtlamalara uymak zorundadır.
- direct: Bu Kodeksin 8. maddesine uygun olarak yasakların ve kısıtlamaların korunması, malların gümrük deposu tarafından gümrük prosedürü altında yerleştirilmesi koşullarıdır.
- pivot: Bu Kodelin 8. maddesine uygun olarak, yasakların ve kısıtlamaların sürdürülmesi, gümrük depolarının gümrük prosedürüne yerleştirilmesinin şartlarıdır.
- human (zeynep): review — ı am not sure
- J1 Gemini (human undecided): round 1: B omits 'тауарларды' (malların) and contains a typo ('Kodelin'), making A more accurate despite minor stylistic flaws. / round 2: A omits "mallar" (goods) entirely and contains a typo ("Kodelin").
- J2 Groq (human undecided): round 1: Better reflects article 8 conditions. / round 2: B better expresses compliance with prohibitions.
- J3 Ollama (human undecided): round 1: A better captures the legal meaning and terminology. / round 2: B, 'malların gümrük deposu tarafından gümrük prosedürü altında yerleştirilmesi' ifadesi daha doğru ve doğal.

## LD045689LD

**Human:** tie  |  **J1 Gemini:** direct  |  **J2 Groq:** tie  |  **J3 Ollama:** review  |  **Council:** review

- KK: Екіншіден, инвестиция тарту үшін салықтық преференцияларды ұсынудың жөн-жосығын өзгертудің кезі келді.
- EN: Secondly, it is time to change the approaches to granting tax preferences to attract investment.
- RU: Во-вторых, пора изменить подходы к предоставлению налоговых преференций для привлечения инвестиций.
- TR reference: İkinci olarak, yatırım çekmek için vergi tercihlerinin tanınmasına yönelik yaklaşımları değiştirmenin zamanı geldi.
- direct: İkincisi, yatırımları çekmek için vergi ayrıcalıklarını sunma düzenlemesini değiştirme zamanı geldi.
- pivot: İkincisi, yatırımları çekmek için vergi üstünlükleri sistemini değiştirme zamanı geldi.
- human (zeynep): tie — Both keep the facts; only wording differs.
- J1 Gemini (human undecided): round 1: B accurately translates 'салықтық преференцияларды ұсынудың жөн-жосығын', whereas A omits 'ұсынудың' and uses unnatural phrasing. / round 2: A accurately translates 'преференцияларды ұсынудың' ('ayrıcalıklarını sunma'), whereas B omits 'ұсынудың' and uses 'üstünlükleri'.
- J3 Ollama (tie vs review): round 1: B, 'vergi ayrıcalıklarını sunma düzenlemesini' kullanır ve daha doğru ifade eder. / round 2: B, 'vergi üstünlükleri sistemini' daha yasal bağlamda uygun.

## LD054918LD

**Human:** tie  |  **J1 Gemini:** pivot  |  **J2 Groq:** review  |  **J3 Ollama:** review  |  **Council:** review

- KK: 2009 жылы "Қазақстанның Солтүстігі – Оңтүстігі" жобасы бойынша қуат тасымалдаудың екінші желісі мен "Солтүстік Қазақстан – Ақтөбе облысы" қуат тасымалдау желісінің құрылысын аяқтау қажет.
- EN: In 2009, construction of the second power transmission line for the North Kazakhstan – South Kazakhstan project, as well as the power transmission line from North Kazakhstanto the Aktyubinsk region must be completed.
- RU: Необходимо в 2009 году завершить строительство второй линии электропередач по проекту "Север-Юг Казахстана" и линии электропередач "Северный Казахстан – Актюбинская область".
- TR reference: Kuzey Kazakistan – Güney Kazakistan projesinin ikinci enerji nakil hattının ve Kuzey Kazakistan'dan Aktyubinsk bölgesine uzanan enerji nakil hattının 2009 yılında tamamlanması gerekmektedir.
- direct: 2009 yılında "Kazakistan'ın Kuzeyi Güney" projesi boyunca ikinci güç taşıma hattı ve "Kazakistan'ın kuzeyi Aktobe Bölgesi" güç taşıma hattı inşaatını tamamlamak gerekmektedir.
- pivot: 2009 yılında "Kuzey Güney Kazakistan" projesi kapsamında ikinci güç aktarım hattı ve "Kuzey Kazakistan Aktobe bölgesi" güç aktarım hattı inşaatının tamamlanması gerekmektedir.
- human (gorkem): tie — İkisi de yılı, iki hattı ve zorunluluğu koruyor; fark yalnızca proje adlarının dilinde.
- J1 Gemini (human undecided): round 1: A preserves the project names and sentence structure much better than B, which translates 'Солтүстігі – Оңтүстігі' as 'Kuzeyi Güney'. / round 2: B correctly translates 'бойынша' as 'kapsamında' and has better phrasing for power transmission lines.
- J2 Groq (tie vs review): round 1: More accurate project name and phrasing / round 2: Both mistranslate project names and details.
- J3 Ollama (tie vs review): round 1: B, 'Қазақстанның Солтүстігі – Оңтүстігі' дәл анықты, A 'Қазақстанның Солтүстігі – Оңтүстігі' дәл анықты емес. / round 2: B, "Солтүстік Қазақстан – Ақтөбе облысы" қуат тасымалдау желісінің құрылысын аяқтау қажет деген құрылымы жоғары құрылымды қамтиды

## LD068724LD

**Human:** review  |  **J1 Gemini:** review  |  **J2 Groq:** pivot  |  **J3 Ollama:** direct  |  **Council:** review

- KK: Балалардың экономикалық немесе әлеуметтік жағдайына немесе жынысына байланысты соғыс іс-қимылдарына тартуға және пайдалануға қатысты балалар осы Хаттамаға қарамастан ерекше қорғансыз болып табылатындықтан балалардың өзгеше мұқтаждықтарын таныды.
- EN: Recognized the special needs of children who are particularly vulnerable to being recruited and used in hostilities contrary to this Protocol because of their economic or social status or gender.
- RU: Признали особые потребности детей, которые являются особенно уязвимыми по отношению к их вербовке и использованию в военных действиях вопреки настоящему Протоколу в связи с их экономическим или социальным положением или полом.
- TR reference: Ekonomik veya sosyal statüleri veya cinsiyetleri nedeniyle bu Protokole aykırı olarak silah altına alınmaya ve çatışmalarda kullanılmaya karşı özellikle savunmasız olan çocukların özel ihtiyaçlarını kabul etmiştir.
- direct: Çocukların ekonomik veya sosyal durumlarına veya cinsiyetlerine bağlı savaş eylemlerine katılımı ve kullanımı ile ilgili olarak, çocuklar bu Protokol'e rağmen özellikle korunmadıkları için çocukların farklı ihtiyaçlarını kabul etmişlerdir.
- pivot: Çocukların diğer ihtiyaçları da kabul edilir, çünkü çocuklar, bu Protokol'e rağmen, ekonomik veya sosyal durumla veya çocukların cinsiyetleriyle ilgili savaş eylemlerinde kullanılması ile ilgili olarak özellikle savunmasızdırlar.
- human (gorkem): review — İkisi de 'özel ihtiyaçlar'ı, 'askere alınma'yı ve 'nedeniyle' ilişkisini bozuyor; biri açıkça daha iyi değil.
- J2 Groq (human undecided): round 1: A correctly conveys vulnerability and special needs. / round 2: B correctly states children are especially vulnerable.
- J3 Ollama (human undecided): round 1: B daha doğru ve hukuki dil kullanır. / round 2: A, 'çocukların farklı ihtiyaçlarını kabul etmişlerdir' daha doğal.

## LD001375LD

**Human:** direct  |  **J1 Gemini:** direct  |  **J2 Groq:** tie  |  **J3 Ollama:** direct  |  **Council:** direct

- KK: Біріккен Ұлттар Ұйымының Бас Ассамблеясы осы талап бойынша қандай да бір шаралар жасау керек болса, тиісті шараларды ұсына алады.
- EN: The General Assembly of the United Nations will recommend appropriate action if any action is necessary in connection with such a claim.
- RU: Генеральная Ассамблея Организации Объединённых Наций будет рекомендовать соответствующие меры, если в связи с таким требованием будет необходимо принять какие-либо меры.
- TR reference: Böyle bir iddiayla bağlantılı olarak herhangi bir eylemin gerekli olması halinde Birleşmiş Milletler Genel Kurulu uygun eylemi önerecektir.
- direct: Birleşmiş Milletler Genel Kurulu, bu talebe göre herhangi bir önlem alınması gerektiğinde uygun önlemler verebilir.
- pivot: Birleşmiş Milletler Genel Kurulu, bu talebe göre herhangi bir önlem alınırsa uygun önlemler verebilir.
- human (gorkem): direct
- J2 Groq (judge undecided): round 1: Both retain obligation and condition / round 2: Both miss “propose” and alter nuance.

## LD003126LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** pivot  |  **J3 Ollama:** review  |  **Council:** pivot

- KK: Фосфор, азот немесе калий минералдық тыңайтқыштар (қарапайым немесе күрделі тыңайтқыштар)
- EN: Phosphorus, nitrogen or potash mineral fertilizers (simple or compound fertilizers)
- RU: Фосфорные, азотные или калийные минеральные удобрения (простые или комплексные удобрения)
- TR reference: Fosfor, azot veya potas mineral gübreleri (basit veya bileşik gübreler)
- direct: Fosfor, azot veya kaliyum mineral gübre (sadece veya karmaşık gübre)
- pivot: Fosfor, azot veya potasyum mineral gübre (sadece veya karmaşık gübre)
- human (zeynep): pivot
- J3 Ollama (judge undecided): round 1: B, 'potasyum' деген қатысты дұрыс түсіндіреді. / round 2: Her iki çeviri de aynı anlama gelmektedir.

## LD004881LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** tie  |  **J3 Ollama:** review  |  **Council:** review

- KK: Қайталап айтамын: елдің бюджетін жай бөліп қана қоймай, ойлы да салмақты инвестициялау қажет.
- EN: I repeat once again: it is necessary not simply to allocate the country's budget, but to invest funds thoughtfully and accurately.
- RU: Ещё раз повторяю: нужно не просто распределять бюджет страны, а инвестировать продуманно и выверено.
- TR reference: Bir kez daha tekrar ediyorum: Sadece ülke bütçesini tahsis etmek değil, fonları dikkatli ve doğru bir şekilde yatırmak da gerekiyor.
- direct: Tekrarlıyorum, sadece ülkenin bütçesini ayırmakla kalmayıp akıllıca yatırım yapmamız gerekiyor.
- pivot: Tekrar söylemek isterim ki, sadece ülkenin bütçesini ayırmak değil, aynı zamanda makul ve dengeli bir şekilde yatırım yapılması gerekmektedir.
- human (mert): pivot
- J2 Groq (judge undecided): round 1: Both convey same idea, equally acceptable. / round 2: Both retain the dual requirement of allocation and wise investment.
- J3 Ollama (judge undecided): round 1: B daha doğal ve akıllı yatırım ifadesi kullanır / round 2: B, 'makul ve dengeli bir şekilde yatırım' деген қатынас құрылымын дұрыс бейнелейді.

## LD005356LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** pivot  |  **J3 Ollama:** review  |  **Council:** pivot

- KK: 461-бап жаңа редакцияда – ҚР 20.04.2023 № 227-VII (01.07.2023 бастап қолданысқа енгізіледі) Заңымен.
- EN: Article 461 – in the wording of the Law of RK from 20.04.2023 № 227-VII (enacted from 01.07.2023).
- RU: Статья 461 – в редакции Закона РК от 20.04.2023 № 227-VII (вводится в действие с 01.07.2023).
- TR reference: Madde 461 – 20.04.2023 № 227-VII (01.07.2023 tarihinden itibaren yürürlüğe giren) tarihli RK Kanununun metni.
- direct: 461 . Maddede yenilik yapıldı 20.04.2023 No 227-VII (01.07.2023 tarihten itibaren yürürlüğe girer)
- pivot: 461. maddenin geçerli versiyonunda , Kazakistan Cumhuriyeti 20.04.2023 No 227-VII Kanunu (01.07.2023 tarihinden itibaren yürürlüğe girmiştir).
- human (gorkem): pivot
- J3 Ollama (judge undecided): round 1: B, '461-бап жаңа редакцияда' деген құқықтық терминді дәл өзгерте алады. / round 2: B, заңнаманың жаңа редакциясын дұрыс бейнелейді және тарихи мәліметтер дұрыс қойылған.

## LD007294LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** review  |  **J3 Ollama:** pivot  |  **Council:** pivot

- KK: Жеке және заңды тұлғалар, қоғамдық немесе жеке ұйымдар сол заңдарды ұстануы тиіс және де көпшілікке түсінікті болып, тиісті түрде күнделікті өмірде қолданылуына мүмкіндігінше күш салуға міндетті.
- EN: Individuals and other legal entities, both public and private, must conform with such legislation and use all appropriate means to help the population as a whole to understand and apply it.
- RU: Физические и юридические лица, общественные или частные организации должны следовать им и всячески способствовать тому, чтобы они были поняты и проводились в жизнь надлежащим образом.
- TR reference: Bireyler ve hem kamu hem de özel diğer tüzel kişiler, bu tür mevzuata uymalı ve bir bütün olarak halkın bu mevzuatı anlamasına ve uygulamasına yardımcı olacak tüm uygun araçları kullanmalıdır.
- direct: Bireysel ve yasal kişiler, toplumsal veya özel kuruluşlar bu yasalara uymalı ve halka açık olmalıdır ve günlük yaşamda uygulanması için mümkün olduğunca çaba göstermelidir.
- pivot: Bireysel ve yasal şahıslar, kamu veya özel kuruluşlar bu yasalara uymalı ve onları halka açık hale getirmeli ve mümkün olduğunca günlük yaşamda uygun bir şekilde uygulamaya çalışmalıdırlar.
- human (mert): pivot
- J2 Groq (judge undecided): round 1: Both add “public” requirement not in source. / round 2: Accurately conveys duty to follow and promote laws; B less precise.

## LD007809LD

**Human:** pivot  |  **J1 Gemini:** review  |  **J2 Groq:** pivot  |  **J3 Ollama:** review  |  **Council:** review

- KK: Түзету мекемелерінің қызметкерлері адамдардың абыройын құрметтеп, тінту кезінде түрмеде отырған өз аналарымен бірге болған балаларды, сондай-ақ тұтқынмен кездесуге келген балаларды тінту кезінде жіті біліктілік, кәсібилік көрсетіп және сыпайылық танытады.
- EN: Prison staff shall demonstrate competence, professionalism and sensitivity and shall preserve respect and dignity when searching both children in prison with their mother and children visiting prisoners.
- RU: Персонал исправительного учреждения демонстрирует компетентность, профессионализм и деликатное отношение и проявляет уважение к человеческому достоинству во время обысков как детей, находящихся в тюрьмах вместе со своими матерями, так и детей, пришедших на свидание с заключёнными.
- TR reference: Cezaevi personeli, hem anneleri hem de mahkumları ziyaret eden çocuklarla birlikte cezaevindeki çocukları ararken yeterlilik, profesyonellik ve duyarlılık gösterecek ve saygı ve onurunu koruyacaktır.
- direct: Ceza kurumları çalışanları, insanların itibarına saygı göstererek, gözaltında bulunan anneleriyle birlikte olan çocukları, ayrıca mahkûmlarla görüşmek için gelen çocukları da gözaltında çok kalifiye, profesyonellik ve kibarlık gösterirler.
- pivot: Ceza kurumlarının çalışanları insanların itibarına saygı duyuyor ve sorgulama sırasında anneleriyle birlikte hapiste olan çocukların yanı sıra mahkûmları görmeye gelen çocukların soruşturmasında sıkı nitelikler, profesyonellik ve nezaket göstermektedirler.
- human (batuhan): pivot
- J1 Gemini (judge undecided): round 1: Both translations severely mistranslate the key legal term 'тінту' (search/frisk) as 'sorgulama/soruşturma' (A) or 'gözaltı' (B). / round 2: A translates searches ('тінту') as 'gözaltı' (custody) and produces ungrammatical phrasing.
- J3 Ollama (judge undecided): round 1: Her iki çeviride faktörler aynı, ancak dil tarzı farklı. / round 2: A, 'gözaltında çok kalifiye, profesyonellik ve kibarlık' деген қатынас құрылымын дұрыс бейнелейді.

## LD011172LD

**Human:** direct  |  **J1 Gemini:** direct  |  **J2 Groq:** review  |  **J3 Ollama:** direct  |  **Council:** direct

- KK: Егер басқа тұлғаның мүддесінде шағым берілсе, прокурордың апелляциялық өтінішхаты келтірілсе, оларда мүддесі үшін шағым беріліп, апелляциялық өтінішхат келтіріліп отырған адамның аты мен тегi, тұрақты тұрғылықты жері немесе тұрған жері (пошталық мекенжайы) көрсетілуі қажет.
- EN: If the complaint is filed, the appellate petition of a prosecutor is brought in behalf of another person, the first name and last name, place of permanent residence or location (mail address) of a person in behalf of whom the complaint or protest is filed, shall be stated in there.
- RU: Если жалоба подается, апелляционное ходатайство прокурора приносится в интересах другого лица, в них следует указать имя и фамилию, место постоянного жительства или место нахождения (почтовый адрес) лица, в интересах которого подаётся жалоба, приносится апелляционное ходатайство.
- TR reference: Şikayetin yapılması halinde, başka bir kişi adına savcının temyiz dilekçesi, adına şikayet veya protesto yapılan kişinin adı ve soyadı, daimi ikamet yeri veya yeri (posta adresi) , orada belirtilecektir.
- direct: Eğer bir başkası adına bir itiraz başvuruluyorsa, prokurorun itiraz başvurusu başvurulduğu takdirde, itiraz başvurusu başvurulan kişinin adı ve soyadı, kalıcı ikamet yeri veya konaklama yeri (poçt adresi) belirtilmelidir.
- pivot: Bir başkası adına bir itiraz başvurusu açılırsa, savcının itiraz başvurusu, başvuru başvurusu açılan kişinin adı ve soyadı, kalıcı ikamet yeri veya ikamet yeri (posta adresi) belirtilen diğer kişinin çıkarı için başvurulmalıdır.
- human (gorkem): direct
- J2 Groq (judge undecided): round 1: Both translations are confusing and unclear / round 2: Both distort the complex requirement; neither accurate.

## LD014916LD

**Human:** direct  |  **J1 Gemini:** direct  |  **J2 Groq:** direct  |  **J3 Ollama:** review  |  **Council:** direct

- KK: Қарау нәтижелері бойынша судья кеңесу бөлмесінде шағымды қанағаттандырусыз қалдыру туралы қаулы шығарады.
- EN: Upon review, the judge in the deliberation room shall issue an order dismissing the complaint.
- RU: По результатам рассмотрения судья в совещательной комнате выносит постановление об оставлении жалобы без удовлетворения.
- TR reference: İncelemenin ardından müzakere odasındaki hakim şikâyetin reddine karar verir.
- direct: Görüşme sonuçları üzerine, yargıç danışmanlık odasında şikayeti tatmin etmeden bırakma kararı çıkarır.
- pivot: Görüşme sonuçlarına göre, danışma odasındaki yargıç şikâyeti memnun bırakmaya karar verir.
- human (zeynep): direct
- J3 Ollama (judge undecided): round 1: B, 'şikâyeti memnun bırakmaya karar verir' ifadesi daha doğru ve hukuki bir ifade sunar. / round 2: B, 'şikâyeti tatmin etmeden bırakma kararı' деген қатынас құрылымын дұрыс бейнелейді.

## LD014969LD

**Human:** direct  |  **J1 Gemini:** review  |  **J2 Groq:** review  |  **J3 Ollama:** review  |  **Council:** review

- KK: Стратегиялық экологиялық бағалау нысанасы іске асырылуы қоршаған ортаға елеулі әсер етуі мүмкін Құжаттардың жобалары, сондай-ақ қолданыстағы Құжаттарға енгізілетін, іске асырылуы қоршаған ортаға елеулі әсер етуі мүмкін өзгерістер және (немесе) толықтырулар болып табылады.
- EN: The subject of the strategic environmental assessment is the draft Documents, the implementation of which may have a significant impact on the environment, as well as changes and (or) additions to the existing Documents, the implementation of which may have a significant impact on the environment.
- RU: Предметом стратегической экологической оценки являются проекты Документов, реализация которых может оказать существенное воздействие на окружающую среду, а также изменения и (или) дополнения, вносимые в действующие Документы, реализация которых может оказать существенное воздействие на окружающую среду.
- TR reference: Stratejik çevresel değerlendirmenin konusu, uygulanması çevre üzerinde önemli bir etkiye sahip olabilecek taslak Belgelerin yanı sıra, uygulanması çevre üzerinde önemli bir etkiye sahip olabilecek mevcut Belgelerde yapılan değişiklikler ve (veya) eklemelerdir. çevre.
- direct: Stratejik çevresel değerlendirme konusu, uygulanmasının çevre üzerinde önemli bir etkisi olabilecek Dokümanların projelerini, aynı zamanda mevcut Dokümanlara dahil edilecek değişiklikleri ve (veya) eklemleri içerir.
- pivot: Stratejik çevre değerlendirmesinin amacı, çevre üzerinde önemli bir etkiye sahip olabilecek belge projelerinin uygulanması ve mevcut belgelere dahil edilebilecek değişiklikler ve (veya) eklemelerdir, bunların uygulanması çevre üzerinde önemli bir etkiye sahip olabilir.
- human (gorkem): direct
- J1 Gemini (judge undecided): round 1: A accurately preserves the syntactic subject and structure of the definition. / round 2: A is more coherent and better structured, while B has typos like 'eklemleri'.
- J2 Groq (judge undecided): round 1: Clear, retains legal elements / round 2: Both keep the essential facts of strategic environmental assessment.
- J3 Ollama (judge undecided): round 1: B, 'çevre üzerinde önemli bir etkiye sahip olabilecek' daha жақсы жасайды. / round 2: B, 'Dokümanların projelerini' terimi daha doğru.

## LD015789LD

**Human:** direct  |  **J1 Gemini:** review  |  **J2 Groq:** tie  |  **J3 Ollama:** review  |  **Council:** review

- KK: Бейбіт жиындар мен ассоциация еркіндіктері құқығын бұзушылар мен теріс пайдаланушылықтың құрбандарында құқықтық қорғаудың тиімді құралы болуын қамтамасыз ету.
- EN: Ensure that victims of violations and abuses of the rights to freedom of peaceful assembly and of association have the right to an effective remedy.
- RU: Обеспечить, чтобы жертвы нарушений прав на свободу мирных собраний и свободу ассоциации и злоупотреблений ими имели право на эффективное средство правовой защиты.
- TR reference: Barışçıl toplanma ve örgütlenme özgürlüğü hakkını ihlal edenlerin ve istismar mağdurlarının etkili bir yasal koruma yoluna sahip olmasını sağlamak.
- direct: Barışlı toplanma ve birleşme özgürlüklerini ihlal edenlerin ve kötüye kullanılma kurbanlarının etkili bir hukuki koruma aracı olmasını sağlamak.
- pivot: Barışlı bir araya gelme ve birleşme özgürlüğünü ihlal edenlerin ve kötü muameleye uğrayanların etkili bir hukuki koruma araçlarına sahip olmasını sağlamak.
- human (mert): direct
- J1 Gemini (judge undecided): round 1: B translates 'құрбандарында ... болуын' correctly as victims having legal protection tools, whereas A says the victims themselves are the tools. / round 2: B uses standard legal terms 'toplanma ve birleşme özgürlükleri' and correctly translates 'құрбандарында' as 'kurbanlarının'.
- J2 Groq (judge undecided): round 1: Both preserve meaning equally / round 2: Both convey the protection of victims of rights violations.
- J3 Ollama (judge undecided): round 1: B, 'kötü muameleye uğrayan' ifadesi daha doğru ve hukuki bir ifade sunar. / round 2: B, бейбіт жиындар мен ассоциация еркіндіктерін дұрыс бейнелейді.

## LD017406LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** pivot  |  **J3 Ollama:** review  |  **Council:** pivot

- KK: Қандай да бір қатысушы мемлекетке қатысты жыл сайынғы баяндамада ескертулерді жариялаудың алдында ол жауап беру үшін саналы мерзімі және осы баяндамада өзінің түсіндірмелері мен ескертулерін жариялау туралы өтінішін білдіру мүмкіндігі бар осы қатысушы мемлекеттің хабарламасы болуы тиіс.
- EN: The publication in the annual report of a comment concerning a State party must be preceded by notice to that State party, which has a reasonable time for reply and may request that its own comments or observations be published in the report.
- RU: Публикации в ежегодном докладе замечания, касающегося какого-либо государства-участника, должно предшествовать уведомление данного государства-участника, которое располагает разумным сроком для ответа и может обратиться с просьбой об опубликовании в этом докладе его собственных комментариев или замечаний.
- TR reference: Herhangi bir Taraf Devletin yıllık raporundaki gözlemlerin yayınlanmasından önce, söz konusu Taraf Devlete, yanıt vermesi için makul bir süre tanınacak ve yorum ve gözlemlerinin bu raporda yayınlanması yönündeki talebini ifade etme fırsatı tanınacak şekilde bildirimi yapılacaktır.
- direct: Herhangi bir katılımcı devletle ilgili yıllık raporda, kaygıların yayınlanmasından önce, bu katılımcı devletin cevap vermek için akıllıca bir süre ve bu raporda kendi açıklamalarını ve kaygılarını yayınlamak için isteklerini ifade etme fırsatı olan bir bildirimi bulunmalıdır.
- pivot: Herhangi bir Taraf Devleti'ne yıllık bir raporda gözlemleri yayınlamadan önce, cevap vermek için makul bir süreye ve bu Taraf Devleti'nden bir bildirime sahip olup, açıklamalarını ve gözlemlerini bu raporda yayınlamak için bir talep yapma olasılığına sahip olmalıdır.
- human (gorkem): pivot
- J3 Ollama (judge undecided): round 1: B, 'bildirimi bulunmalıdır' ifadesi daha doğrudur ve metnin yapısına uygun. / round 2: B, 'Taraf Devleti' ifadesi daha doğal ve mevcut dilde daha yaygındır.

## LD018110LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** review  |  **J3 Ollama:** pivot  |  **Council:** pivot

- KK: Мұғалімдер мен басқа мамандар осы мәселелердің алдын алып, шеше алатындай оқытып, сондай-ақ оларды қажетті құрылғылармен қаматамасыз ету керек.
- EN: Teachers and other professionals should be trained and equipped to prevent and solve these problems.
- RU: Следует обучать учителей и других специалистов, а также оснащать их необходимым оборудованием, с тем чтобы они могли предотвращать и решать эти проблемы.
- TR reference: Öğretmenlerin ve diğer profesyonellerin bu sorunları önlemek ve çözmek için eğitim ve donanıma sahip olmaları gerekmektedir.
- direct: Öğretmenler ve diğer uzmanlar bu konularda önceden eğitilmeli ve çözülebilir hale getirilmelidir, ayrıca gerekli ekipmanlarla donatılmalıdır.
- pivot: Öğretmenler ve diğer profesyoneller bu sorunları önceden çözmek için eğitilmeli ve gerekli ekipmanlarla donatılmalıdır.
- human (mert): pivot
- human (zeynep): pivot
- J2 Groq (judge undecided): round 1: Both keep obligations and equipment provision. / round 2: Includes prevention and equipment provision; B less complete.

## LD021944LD

**Human:** direct  |  **J1 Gemini:** direct  |  **J2 Groq:** tie  |  **J3 Ollama:** direct  |  **Council:** direct

- KK: Комиссия тергеу жүргізу үшін барлық қажетті ақпаратты сұратып, тергеуді осы Принциптерге сай жүргізуге құқылы.
- EN: The commission shall have the authority to obtain all information necessary to the inquiry and shall conduct the inquiry as provided for under these Principles.
- RU: Комиссия имеет право затребовать всю необходимую для проведения расследования информацию и проводит расследование в соответствии с настоящими Принципами.
- TR reference: Komisyon, soruşturma için gerekli tüm bilgileri toplama yetkisine sahip olacak ve soruşturmayı bu İlkeler kapsamında öngörüldüğü şekilde yürütecektir.
- direct: Komisyon, soruşturma yürütmek için gerekli tüm bilgileri talep edip soruşturmayı bu İlkelere göre yürütme hakkına sahiptir.
- pivot: Komisyon, bir soruşturma yürütmek ve bu ilkelere uygun olarak soruşturmayı yürütmek için gerekli olan tüm bilgileri talep etme hakkına sahiptir.
- human (zeynep): direct
- J2 Groq (judge undecided): round 1: Both preserve commission's right to request info and conduct investigation. / round 2: Both preserve the commission's rights equally.

## LD021967LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** review  |  **J3 Ollama:** pivot  |  **Council:** pivot

- KK: 2000 жылмен салыстырғанда 2008 жылы-ақ, жоспарланғанынан екі жыл бұрын, біз республика ІЖӨ-сінің көлемін екі еселедік және мемлекеттің әлеуметтік міндеттемелерін тиімді орындадық.
- EN: Back in 2008 we doubled the volume of the republic's GDP as compared with 2000 two years earlier than planned and effectively fulfilled the social obligations of the state.
- RU: Ещё в 2008 году в сравнении с 2000 годом на два года раньше запланированного мы удвоили объём ВВП республики, и эффективно выполнили социальные обязательства государства.
- TR reference: 2008 yılında, cumhuriyetin GSYİH hacmini 2000 yılına kıyasla planlanandan iki yıl önce iki katına çıkardık ve devletin sosyal yükümlülüklerini etkili bir şekilde yerine getirdik.
- direct: 2000 yılına kıyasla 2008'de, planlanmadan iki yıl önce, cumhuriyetin GSYİH oranını ikiye katladık ve devletin sosyal yükümlülüklerini etkili bir şekilde yerine getirdik.
- pivot: 2000 ile karşılaştırıldığında, 2008'de, planlandığından iki yıl önce, cumhuriyetin GSYİH'sini ikiye katladık ve devletin sosyal yükümlülüklerini etkili bir şekilde yerine getirdik.
- human (gorkem): pivot
- J2 Groq (judge undecided): round 1: Accurately reflects timing and GDP doubling / round 2: Both retain facts about GDP doubling and social obligations.

## LD025624LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** pivot  |  **J3 Ollama:** review  |  **Council:** pivot

- KK: Конституциялық Кеңеске өтініш берудің нысаны мен мазмұны
- EN: Form and Contents of Appeal to the Constitutional Council
- RU: Форма и содержание обращения в Конституционный Совет
- TR reference: Anayasa Konseyine Başvuru Şekli ve İçeriği
- direct: Anlaşmanın biçimi ve içeriği
- pivot: Anayasa Konseyi'ne başvuru şekli ve içeriği
- human (batuhan): pivot
- human (mert): pivot
- J3 Ollama (judge undecided): round 1: B, 'Anlaşmanın biçimi ve içeriği' daha жанжалы құрылымды өтінішті түсіндіреді. / round 2: B daha doğru ve hukuki terimlerle ifade edilmiştir.

## LD029879LD

**Human:** pivot  |  **J1 Gemini:** tie  |  **J2 Groq:** tie  |  **J3 Ollama:** review  |  **Council:** tie

- KK: Жаһандық дағдарыстардың шығу төркіні біздерге байланысты емес.
- EN: The origins of global crises do not depend on us.
- RU: От нас не зависит происхождение глобальных кризисов.
- TR reference: Küresel krizlerin kökenleri bize bağlı değil.
- direct: Küresel krizlerin kaynağı bize bağlı değil.
- pivot: Küresel krizlerin kökenleri bize bağlı değildir.
- human (zeynep): pivot
- J1 Gemini (judge undecided): round 1: Both translations convey the exact meaning accurately with minor synonym variations. / round 2: Both translations are accurate and natural.
- J2 Groq (judge undecided): round 1: Both convey that crisis origins are not linked to us. / round 2: Both correctly render the statement.
- J3 Ollama (judge undecided): round 1: B, 'kaynağı bize bağlı değil' daha doğru ifade eder. / round 2: B, 'kökenleri' daha yasal bağlamda uygun.

## LD032586LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** tie  |  **J3 Ollama:** pivot  |  **Council:** pivot

- KK: Осы баптың 3-тармағында арнайы, демпингке қарсы, өтемақы баждарын төлеудің өзге мерзімі белгіленген жағдайды қоспағанда, арнайы, демпингке қарсы, өтемақы баждарын төлеу мерзімдері осы Кодекстің 157, 163, 174, 216, 217, 233, 242, 254, 278, 288, 297, 306, 322, 328, 362, 367 және 378-баптарына, осы баптың 2-тармағына сәйкес айқындалады.
- EN: The time periods for payment of special, anti-dumping, countervailing duties shall be determined in accordance with Articles 157, 163, 174, 216, 217, 233, 242, 254, 278, 288, 297, 306, 322, 328, 362, 367 and 378 of this Code, with paragraph 2 of this article, except for the case when another time period for payment of anti-dumping, countervailing duties is established by paragraph 3 of this article.
- RU: Сроки уплаты специальных, антидемпинговых, компенсационных пошлин определяются в соответствии со статьями 157, 163, 174, 216, 217, 233, 242, 254, 278, 288, 297, 306, 322, 328, 362, 367 и 378 настоящего Кодекса, с пунктом 2 настоящей статьи, за исключением случая, когда иной срок уплаты антидемпинговых, компенсационных пошлин установлен пунктом 3 настоящей статьи.
- TR reference: Özel, anti-damping, telafi edici vergilerin ödeme süreleri 157, 163, 174, 216, 217, 233, 242, 254, 278, 288, 297, 306, 322, 328, 362. maddelere göre belirlenecektir. Bu Kanunun 367 ve 378'i, bu maddenin 2. paragrafı ile birlikte, anti-damping ödemesi için başka bir sürenin, bu maddenin 3. paragrafı ile telafi edici vergilerin belirlenmesi durumu hariç.
- direct: Özel, anti-demping, kompensasyon ücretlerinin ödeme süreleri 157, 163, 174, 216, 217, 233, 242, 254, 278, 288, 297, 306, 322, 328, 362, 367 ve 378 maddelere uygun olarak belirlenir .
- pivot: Özel, anti-dumping, tazminatlı ücretlerin ödeme süreleri, bu Kodun 157, 163, 174, 216, 217, 233, 242, 254, 278, 288, 297, 306, 322, 328, 362, 367 ve 378 maddelerine uygun olarak belirlenir.
- human (mert): pivot
- J2 Groq (judge undecided): round 1: Both omit exception and paragraph reference / round 2: Both omit the exception clause equally.

## LD034126LD

**Human:** direct  |  **J1 Gemini:** direct  |  **J2 Groq:** direct  |  **J3 Ollama:** review  |  **Council:** direct

- KK: Қабылданған шаралар жемісін беріп жатыр.
- EN: The measures taken are bearing fruit.
- RU: Принятые меры дают свои плоды.
- TR reference: Alınan tedbirler sonuç veriyor.
- direct: Alınan önlemler sonuç veriyor.
- pivot: Alındığı tedbirler meyve veriyor.
- human (zeynep): direct
- J3 Ollama (judge undecided): round 1: Екеуі де құқықтық мағынасын сақтайды, бірақ A қатты табыстыра қойған. / round 2: B daha doğal ve hukuki dilde ifade edilmiştir.

## LD034566LD

**Human:** direct  |  **J1 Gemini:** tie  |  **J2 Groq:** tie  |  **J3 Ollama:** review  |  **Council:** tie

- KK: Үкіметке инновациялық кластерлердің инфрақұрылымын дамыту үшін қажетті қаражатты көздеуді тапсырамын.
- EN: I instruct the Government to provide the necessary funds for the development of infrastructure of innovation clusters.
- RU: Поручаю Правительству предусмотреть необходимые средства для развития инфраструктуры инновационных кластеров.
- TR reference: Hükümete, yenilik kümelenmelerinin altyapısının geliştirilmesi için gerekli fonları sağlaması talimatını veriyorum.
- direct: Hükümet'e yenilikçi klasterlerin altyapısını geliştirmek için gerekli fonları ayırmasını tavsiye ediyorum.
- pivot: Hükümet'e yenilikçi klüsterlerin altyapısının geliştirilmesi için gerekli fonları ayırmasını tavsiye ediyorum.
- human (mert): direct
- J1 Gemini (judge undecided): round 1: Both translate the sentence essentially identically (both translate тапсырамын as tavsiye ediyorum instead of talimat veriyorum). / round 2: Both translations are virtually identical in meaning and share the same inaccuracy for the main verb.
- J2 Groq (judge undecided): round 1: Both lose imperative 'order' nuance / round 2: Both miss the imperative nuance, otherwise similar.
- J3 Ollama (judge undecided): round 1: B, 'altyapısının geliştirilmesi' ifadesi kaynak metindeki 'инфрақұрылымын дамыту' дәл анықты. / round 2: B, altyapı geliştirilmesi ifadesini daha doğru yansıtır.

## LD035043LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** review  |  **J3 Ollama:** pivot  |  **Council:** pivot

- KK: Төтенше жағдайдың қолданылуы кезеңінде туындаған жағдайларда тауарлар бүлінген, жоғалған кезде қылмыстық қудалауды жүргізетін органның осы Кодекстің 215-бабының 7-1-тармағына сәйкес жасалған салықтық тіркелімде көрсетілген мәліметтер бар тауарлар (салық төлеуші жергілікті атқарушы орган қалыптастыратын тізілімге енгізілген кезде көрсетілген жергілікті атқарушы орган құрған комиссияның шешімі бойынша, төтенше жағдайдың қолданылуы кезеңінде келтірілген мүліктік зиянның өтеміне ақша алынған тауарларды қоспағанда) бойынша салық төлеушіні төтенше жағдайға байланысты қылмыстық істер бойынша жәбірленуші деп тану туралы қаулысының көшірмесі болған кезде, есепке жатқызылатын қосылған құн салығының сомасын азайтуды жүргізбейді.
- EN: In the event of damage, loss of goods in cases that arose during the state of emergency, the amount of VAT subject to the offset shall not be reduced if there is a copy of the decision of the body conducting a criminal prosecution on recognizing the taxpayer as a victim in criminal cases related to the state of emergency, on goods (with the exception of goods for which money was received to compensate for property damage caused during the state of emergency, by the decision of the commission created by the local executive body, when the taxpayer is included in the register formed by the specified local executive body), for which there must be information reflected in the tax register compiled in accordance with paragraph 7-1 of Article 215 of this Code.
- RU: При порче, утрате товаров в случаях, возникших в период действия чрезвычайного положения, уменьшение суммы налога на добавленную стоимость, относимого в зачёт, не производится при наличии копии постановления органа, ведущего уголовное преследование, о признании налогоплательщика потерпевшим по уголовным делам, связанным с чрезвычайным положением, по товарам (за исключением товаров, по которым получены деньги на возмещение имущественного вреда, причинённого в период действия чрезвычайного положения, по решению комиссии, созданной местным исполнительным органом, при включении налогоплательщика в реестр, формируемый указанным местным исполнительным органом), по которым имеются сведения, отражённые в налоговом регистре, составленном в соответствии с пунктом 7-1 статьи 215 настоящего Кодекса.
- TR reference: Olağanüstü hal döneminde ortaya çıkan hallerde hasar, mal kaybı halinde, cezai kovuşturmayı yürüten kurumun vergi mükellefini tanımaya ilişkin kararının bir örneğinin bulunması halinde mahsup konusu KDV tutarında indirim yapılmaz. olağanüstü hal ile ilgili ceza davalarında mağdur olarak mallar (yerel yürütme organı tarafından oluşturulan komisyon kararı ile olağanüstü hal sırasında meydana gelen maddi zararın tazmini için para alınan mallar hariç) vergi mükellefi, belirtilen yerel yürütme organı tarafından oluşturulan sicile dahil edildiğinde), bu Kanunun 215. maddesinin 7-1. paragrafına uygun olarak derlenen vergi siciline yansıtılan bilgilerin bulunması gerekir.
- direct: Kaybetme durumunda, acil durumun geçerliliği döneminde meydana gelen durumlarda, mallar bozuldu, kaybedildiğinde, bu Kodeksin 215. maddesinin 7-1. maddesine uygun olarak oluşturulan vergi kayıtlarında belirtilen bilgiler bulunan mallar (vergici yerel bir icracı tarafından oluşturulan rejime yerleştirildiğinde belirtilen yerel icracı organ tarafından oluşturulan bir komisyonun kararına göre, acil durumun geçerliliği döneminde meydana gelen mülki zararın telafi edilmesi için para alınan mallar hariç) ile ilgili suç işlerinde yaralı olarak kabul edilmesiyle ilgili suçlu kararının bir kopyasının bulunması durumunda, hesaba çekilecek ek değer vergisi miktarının azaltılmasını yürütmez.
- pivot: Bu Kanunun 215. maddesinin 7-1. noktasına uygun olarak vergi rejistrisinde kaydedilen verilere sahip olan mallar, acil durum döneminde hasar gördüğünde, kaybedildiğinde, suç işlemini yürüten organın, vergi mükellefinin acil durumla ilgili suç davalarında kurban olarak tanınması hakkındaki fermanının bir kopyası bulunurken (yerel icra organının kararıyla acil durum döneminde meydana gelen mülki zararın telafi edilmesi için para alan mallar hariç, vergi mükellefinin yerel icra organı tarafından oluşturulan kayıtta yer aldığı takdirde), düşürülecek ek değer vergisi miktarı azaltılmayacak.
- human (mert): pivot
- J2 Groq (judge undecided): round 1: Both translations are confusing and may miss legal nuances. / round 2: More accurate legal phrasing for non‑reduction of VAT.

## LD042107LD

**Human:** direct  |  **J1 Gemini:** tie  |  **J2 Groq:** review  |  **J3 Ollama:** direct  |  **Council:** review

- KK: Аталмыш құқықтардың құрамына атап айтқанда келесілер кіреді: өмір сүру құқығы; теңдік құқығы; бостандық құқығы және жеке басының дербес құқықтылығы; заңға сәйкес теңдей қорғау құқығы; қандай да болмасын түрдегі дискриминацияға ұшырамау құқығы; физикалық және психикалық денсаулығының ең жоғары деңгейіне жету құқығы; және қолайлы жұмыс жағдайларына деген құқық; азаптауларға, және тағы басқа да қатыгез, адамгершілікке жатпайтын немесе ар-намысын таптайтын іс-әрекет немесе жаза түрлеріне ұшырамау құқығы.
- EN: These rights include, inter alia: the right to life; the right to equality; the right to liberty and security of person; the right to equal protection under the law; the right to be free from all forms of discrimination; the right to the highest standard attainable of physical and mental health; the right to just and favourable conditions of work; the right not to be subjected to torture, or other cruel, inhuman or degrading treatment or punishment.
- RU: Эти права включают, в частности: право на жизнь; право на равенство; право на свободу и личную неприкосновенность; право на равную защиту в соответствии с законом; право не подвергаться дискриминации в какой бы то ни было форме; право на наивысший достижимый уровень физического и психического здоровья; право на справедливые и благоприятные условия труда; право не подвергаться пыткам и другим жестоким, бесчеловечным или унижающим достоинство видам обращения или наказания.
- TR reference: Bu haklar, diğerlerinin yanı sıra şunları içerir: yaşam hakkı; eşitlik hakkı; Kişi özgürlüğü ve güvenliği hakkı; kanun kapsamında eşit korunma hakkı; her türlü ayrımcılığa maruz kalmama hakkı; ulaşılabilir en yüksek standartta fiziksel ve zihinsel sağlık hakkına sahip olma hakkı; adil ve elverişli çalışma koşullarına sahip olma hakkı; İşkenceye veya diğer zalimane, insanlık dışı veya aşağılayıcı muamele veya cezaya maruz kalmama hakkı.
- direct: Bu haklar şunları içerir: yaşama hakkı; eşitlik hakkı; özgürlük hakkı ve bireyin kişisel hakları; yasalara göre eşit koruma hakkı; herhangi bir şekilde ayrımcılığa maruz kalma hakkı; en yüksek fiziksel ve ruhsal sağlığa erişme hakkı; ve uygun çalışma koşullarına maruz kalma hakkı; işkenceye maruz kalma hakkı; ve diğer acımasız, insani olmayan veya onuru ezilen eylem veya ceza türlerine maruz kalma hakkı.
- pivot: Bu haklar, özellikle de: yaşam hakkı; eşitlik hakkı; özgürlük hakkı ve bireysel haklar; yasal olarak eşit koruma hakkı; herhangi bir ayrımcılığa maruz kalma hakkı; en yüksek fiziksel ve zihinsel sağlığa kavuşma hakkı; ve olumlu çalışma koşullarına maruz kalma hakkı; işkenceye maruz kalma hakkı ve diğer acımasız, insanlık dışı veya aşağılayıcı muamele veya cezalandırma biçimleri.
- human (zeynep): direct
- J1 Gemini (judge undecided): round 1: Both translations critically fail by omitting the negation 'ұшырамау' (not to be subjected to) for discrimination and torture. / round 2: Both translations fail critically by reversing the legal meaning, translating the right NOT to be subjected to torture/discrimination as a right to it.
- J2 Groq (judge undecided): round 1: Both miss/alter rights, especially torture clause. / round 2: Both distort several rights; unclear which is closer.

## LD043830LD

**Human:** pivot  |  **J1 Gemini:** review  |  **J2 Groq:** review  |  **J3 Ollama:** review  |  **Council:** review

- KK: Осы мақсатта Ынтымақтастықтың негіздемелік бағдарламасының мониторингі мен бағалау процестері ТДМ мониторингінің ұлттық жүйесімен барынша тығыз байланысты болады.
- EN: To that end, the Cooperation Framework monitoring and evaluation processes will be harmonised as closely as possible with the national SDG monitoring system.
- RU: С этой целью процессы мониторинга и оценки Рамочной программы сотрудничества будут максимально тесно увязаны с национальной системой мониторинга ЦУР.
- TR reference: Bu amaçla, İşbirliği Çerçevesi izleme ve değerlendirme süreçleri, ulusal Sürdürülebilir Kalkınma Hedefleri izleme sistemiyle mümkün olduğunca yakın bir şekilde uyumlu hale getirilecektir.
- direct: Bu amaçla, İşbirliği Temel Programının izleme ve değerlendirme süreçleri, KTM'nin ulusal izleme sistemi ile en sıkı şekilde ilişkilendirilecek.
- pivot: Bu amaçla, Çerçeve İşbirliği Programının izleme ve değerlendirme süreçleri, MDG'lerin ulusal izleme sistemine yakından bağlı olacaktır.
- human (batuhan): pivot
- J1 Gemini (judge undecided): round 1: Both translations fail on the acronym ТДМ (SDGs): B introduces an incorrect UN acronym (MDGs), while A invents 'KTM' and mistranslates 'негіздемелік'. / round 2: A correctly translates 'негіздемелік' as 'çerçeve', while B invents the acronym 'KTM' and misinterprets the framework program.
- J2 Groq (judge undecided): round 1: Both misrender the acronym and relationship. / round 2: A uses correct MDG reference and terminology.
- J3 Ollama (judge undecided): round 1: B, 'ТДМ мониторингінің ұлттық жүйесімен' ifadesini daha doğru bir şekilde aktarır. / round 2: B, 'KTM'nin ulusal izleme sistemi' ifadesi daha doğal ve idari bağlamda ifade edilmiştir.

## LD045723LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** pivot  |  **J3 Ollama:** review  |  **Council:** pivot

- KK: Қорғалуға құқығы бар куәнің өзінің құқықтары мен заңды мүдделеріне қатысты, оның ішінде сараптама жүргізу және қауіпсіздік шараларын қолдану туралы өтінішхаттар мәлімдеуге құқығы бар.
- EN: A witness who has the right to defense has the right to make motions concerning his or her rights and legitimate interests, including for expert examination and application of security measures.
- RU: Свидетель, имеющий право на защиту, имеет право заявлять ходатайства, касающиеся его прав и законных интересов, в том числе о производстве экспертизы и применении мер безопасности.
- TR reference: Savunma hakkına sahip bir tanığın, bilirkişi incelemesi ve güvenlik tedbirlerinin uygulanması da dahil olmak üzere, haklarına ve meşru menfaatlerine ilişkin talepte bulunma hakkı vardır.
- direct: Korunma hakkına sahip şahit, kendi hakları ve yasal çıkarları ile ilgili, örgütlenme ve güvenlik önlemlerinin uygulanması ile ilgili başvuruları ifade etme hakkına sahiptir.
- pivot: Koruma hakkına sahip bir tanık, bir soruşturmanın yürütülmesi ve güvenlik önlemlerinin uygulanması dahil olmak üzere kendi hakları ve meşru çıkarları ile ilgili başvuruları ifade etme hakkına sahiptir.
- human (batuhan): pivot
- J3 Ollama (judge undecided): round 1: B, 'Қорғалуға құқығы бар куәнің өзінің құқықтары мен заңды мүдделеріне қатысты' дәл анықты, A 'Қорғалуға құқығы бар куәнің өзінің құқықтары мен заңды мүдделеріне қатысты' дәл анықты емес. / round 2: B, 'soruşturmanın yürütülmesi' ifadesi tələbənin əhəmiyyətini daha yaxşı saxlayır.

## LD048312LD

**Human:** direct  |  **J1 Gemini:** review  |  **J2 Groq:** review  |  **J3 Ollama:** direct  |  **Council:** review

- KK: Жер қойнауын геологиялық зерттеу жөніндегі жобалау құжаттары
- EN: Project documents on geological survey of subsoil
- RU: Проектные документы по геологическому изучению недр
- TR reference: Toprak altının jeolojik araştırmasına ilişkin proje belgeleri
- direct: Yeraltı geolojik araştırması için proje belgeleri
- pivot: Toprak altındaki jeolojik keşif projesi belgeleri
- human (batuhan): direct
- J1 Gemini (judge undecided): round 1: B accurately translates 'жер қойнауын ... зерттеу' (yeraltı araştırması), whereas A inaccurately translates it as 'toprak altındaki ... keşif'. / round 2: B is grammatically accurate, whereas A misspells 'jeolojik' as 'geolojik'.
- J2 Groq (judge undecided): round 1: B accurately renders 'subsoil geological survey'. / round 2: Both render the term accurately.

## LD048488LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** pivot  |  **J3 Ollama:** review  |  **Council:** pivot

- KK: "Өндірушілер одағы" ҮЕҰ
- EN: NGO "Growers Union"
- RU: НПО "Союз производителей"
- TR reference: STK "Üreticiler Birliği"
- direct: &amp; quot; Üreticiler Birliği &amp; quot;
- pivot: &amp; quot; Üreticiler Birliği &amp; quot; NGO
- human (mert): pivot
- J3 Ollama (judge undecided): round 1: B daha iyi ifade edilmiş ve mevcut kavramları daha net şekilde yansıtmaktadır / round 2: Екеуі де дәл және ұқыпты қатысты.

## LD049761LD

**Human:** direct  |  **J1 Gemini:** direct  |  **J2 Groq:** direct  |  **J3 Ollama:** review  |  **Council:** direct

- KK: Кәсіби мемлекет.
- EN: A professional state.
- RU: Профессиональное государство.
- TR reference: Profesyonel bir devlet.
- direct: Profesyonel bir devlet.
- pivot: Bu profesyonel bir durum.
- human (zeynep): direct
- J3 Ollama (judge undecided): round 1: B, 'profesyonel bir devlet' daha iyi ifade eder. / round 2: B, 'кәсіби мемлекет' деген ұғымды дұрыс түсіндіреді.

## LD052453LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** review  |  **J3 Ollama:** review  |  **Council:** review

- KK: Еркін кеден аймағы кедендік рәсімімен орналастырылған тауарларды және еркін кеден аймағы кедендік рәсімімен орналастырылған тауарлардан дайындалған (алынған) тауарларды есепке алуды жүргізу, сондай-ақ кеден органына осындай тауарлар туралы есептілікті ұсыну тәртібін уәкілетті орган айқындайды.
- EN: The procedure for keeping records of goods, placed under the customs procedure of the free customs zone and goods, manufactured (received) from goods, placed under the customs procedure of the free customs zone, as well as reporting on such goods to the customs authority, shall be determined by the authorized body.
- RU: Порядок ведения учёта товаров, помещённых под таможенную процедуру свободной таможенной зоны, и товаров, изготовленных (полученных) из товаров, помещённых под таможенную процедуру свободной таможенной зоны, а также представления отчётности о таких товарах таможенному органу определяется уполномоченным органом.
- TR reference: Serbest gümrük bölgesi gümrük rejimine tabi mallar ile serbest gümrük bölgesi gümrük rejimine tabi mallardan üretilen (teslim alınan) malların kayıtlarının tutulması ve bu malların gümrük idaresine bildirilmesi prosedürü yetkili kuruluş tarafından belirlenecektir.
- direct: Özgür gümrük bölgesi gümrük prosedürü altında yerleştirilen ürünlerin ve serbest gümrük bölgesi gümrük prosedürü altında yerleştirilen ürünlerden hazırlanmış (alınan) ürünlerin hesaba çekilmesi, aynı zamanda bu tür ürünler hakkında gümrük organına bir rapor sunma prosedürü, yetkili organ tarafından belirlenir.
- pivot: Özgür Gümrük Bölgesi'nin gümrük prosedürüne giren ürünlerin ve serbest gümrük bölgesi'nin gümrük prosedürüne giren ürünlerden hazırlanan ( alınan) ürünlerin kaydedilmesi ve bu ürünler hakkında gümrük otoritesine rapor sunulması için prosedür yetkili otorite tarafından belirlenir.
- human (mert): pivot
- J2 Groq (judge undecided): round 1: A clearer legal procedure wording / round 2: Both retain facts and legal style.
- J3 Ollama (judge undecided): round 1: B, 'hesaba çekilmesi' ifadesi daha doğal ve yasal bağlamı yansıtır. / round 2: B, тауарларды есепке алуды және кеден органына есептілікті ұсыну тәртібін дұрыс бейнелейді.

## LD054242LD

**Human:** direct  |  **J1 Gemini:** review  |  **J2 Groq:** tie  |  **J3 Ollama:** direct  |  **Council:** review

- KK: Халықаралық шартта көзделген жағдайларда тапсырманы орындау кезінде басқа мемлекеттің құзыретті мекемесінің өкілі қатыса алады.
- EN: In cases provided by the international treaty, the representative of a competent institution of the other state may attend upon execution of an instruction.
- RU: В случаях, предусмотренных международным договором, при исполнении поручения может присутствовать представитель компетентного учреждения другого государства.
- TR reference: Milletlerarası andlaşmanın öngördüğü hallerde, bir talimatın yerine getirilmesi üzerine diğer devletin yetkili kurumunun temsilcisi de hazır bulunabilir.
- direct: Uluslararası Anlaşmada öngörülen durumlarda görevlerin yerine getirilmesi sırasında başka bir devletin yetkili kurumunun temsilcisi katılabilir.
- pivot: Uluslararası antlaşmada belirtilen durumlarda, başka bir devletin yetkili kurumunun temsilcisi görevin yerine getirilmesine katılabilir.
- human (batuhan): direct
- J1 Gemini (judge undecided): round 1: A forms a grammatically correct sentence connecting the action to 'katılabilir', whereas B changes the singular 'тапсырманы' to plural and lacks proper case marking. / round 2: A accurately translates 'кезінде' as 'sırasında', while B changes the meaning to participating in the assignment itself.
- J2 Groq (judge undecided): round 1: Both preserve meaning; style similar. / round 2: Both retain meaning.

## LD056984LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** tie  |  **J3 Ollama:** pivot  |  **Council:** pivot

- KK: Әлемдік тәжірибе көрсетіп отырғандай, ел тұрғындарының денсаулығына әсер ететін ең маңызды фактор – мемлекет тарапынан аурудың алдын алу, екінші жағынан, салауатты өмір салтын насихаттау шаралары.
- EN: Global experience shows that the most important factor influencing the health of a country's population is governmental steps to prevent diseases on the one hand, and to encourage healthy lifestyles on the other.
- RU: Мировой опыт показывает, что важнейший фактор, влияющий на здоровье населения страны, – это шаги государства по предотвращению заболеваний, с одной стороны, и стимулирование здорового образа жизни, с другой.
- TR reference: Küresel deneyimler, bir ülke nüfusunun sağlığını etkileyen en önemli faktörün, hükümetlerin bir yandan hastalıkları önleme, diğer yandan sağlıklı yaşam tarzını teşvik etme yönünde attığı adımlar olduğunu gösteriyor.
- direct: Dünya tecrübesinin gösterdiği gibi, ülke halkının sağlığını etkileyen en önemli faktör devlet tarafından hastalık önleme ve diğer taraftan sağlıklı yaşam tarzı teşvik etmektir.
- pivot: Dünya tecrübesinin gösterdiği gibi, ülkenin sakinlerinin sağlığını etkileyen en önemli faktör devlet tarafından hastalıkların önlenmesi, diğer taraftan sağlıklı yaşam tarzlarının teşvik edilmesidir.
- human (batuhan): pivot
- human (mert): pivot
- J2 Groq (judge undecided): round 1: Both preserve the factor description. / round 2: Both preserve facts equally.

## LD057644LD

**Human:** pivot  |  **J1 Gemini:** review  |  **J2 Groq:** review  |  **J3 Ollama:** review  |  **Council:** review

- KK: Растайтын құжаттарды көрсеткен кезде Ұлы Отан соғысының ардагерлері, жеңілдіктер бойынша Ұлы Отан соғысының ардагерлеріне теңестірілген ардагерлер және басқа мемлекеттердің аумағындағы ұрыс қимылдарының ардагерлері, Ұлы Отан соғысы жылдарында тылдағы қажырлы еңбегі мен мінсіз әскери қызметі үшін бұрынғы КСР Одағының ордендерімен және медальдарымен наградталған адамдар, 1941 жылғы 22 маусым – 1945 жылғы 9 мамыр аралығында кемінде алты ай жұмыс істеген (қызмет өткерген) және Ұлы Отан соғысы жылдарында тылдағы қажырлы еңбегі мен мінсіз әскери қызметі үшін бұрынғы КСР Одағының ордендерімен және медальдарымен наградталмаған адамдар, мүгедектігі бар адамдар, сондай-ақ бала жасынан мүгедектігі бар адамның, мүгедектігі бар баланың ата-анасының бірі, қорғаншылар (қамқоршылар), мемлекеттік ұйымдар туу туралы куәліктер тіркелгені және қайтадан берілгені үшін мемлекеттік баж төлеуден босатылады.
- EN: The state duty on registration of vital records is not paid by veterans of the Great Patriotic War, veterans equated in benefits to veterans of the Great Patriotic War, and veterans of military operations on the territory of other states, persons awarded orders and medals of the former USSR for selfless work and impeccable military service in the rear during the Great Patriotic War, persons who worked (served) for at least six months from June 22, 1941 to May 9, 1945 and were not awarded orders and medals of the former USSR for selfless work and impeccable military service in the rear during the Great Patriotic War, the disabled, as well as one of the parents of a disabled person from childhood, a disabled child, guardians (custodians), state organizations for registration and issuance of repeated birth certificates provided that they produce supporting documents.
- RU: Ветераны Великой Отечественной войны, ветераны, приравнённые по льготам к ветеранам Великой Отечественной войны, и ветераны боевых действий на территории других государств, лица, награждённые орденами и медалями бывшего Союза ССР за самоотверженный труд и безупречную воинскую службу в тылу в годы Великой Отечественной войны, лица, проработавшие (прослужившие) не менее шести месяцев с 22 июня 1941 года по 9 мая 1945 года и не награждённые орденами и медалями бывшего Союза ССР за самоотверженный труд и безупречную воинскую службу в тылу в годы Великой Отечественной войны, лица с инвалидностью, а также один из родителей лица с инвалидностью с детства, ребёнка с инвалидностью, опекуны (попечители), государственные организации освобождаются от уплаты государственной пошлины за регистрацию и выдачу повторных свидетельств о рождении при предъявлении подтверждающих документов.
- TR reference: Hayati kayıtların kaydedilmesine ilişkin devlet vergisi, Büyük Vatanseverlik Savaşı gazileri, Büyük Vatanseverlik Savaşı gazileriyle eşit haklara sahip gaziler ve diğer devletlerin topraklarındaki askeri operasyon gazileri, emir ve madalya alan kişiler tarafından ödenmez. Büyük Vatanseverlik Savaşı sırasında özverili çalışma ve arkada kusursuz askerlik hizmeti nedeniyle eski SSCB, 22 Haziran 1941'den 9 Mayıs 1945'e kadar en az altı ay çalışan (hizmet eden) ve eski SSCB'nin emir ve madalyalarını almayan kişiler Büyük Vatanseverlik Savaşı sırasında özverili çalışma ve arkada kusursuz askerlik hizmeti için, engellilerin yanı sıra çocukluktan itibaren engelli bir kişinin ebeveynlerinden biri, engelli bir çocuk, veliler (veliler), kayıt ve tekrarlanan devlet kuruluşlarının verilmesi için Destekleyici belgeler ibraz etmeleri şartıyla doğum belgeleri.
- direct: Kanıtlayıcı belgeleri gösterirken, Büyük Vatan Savaşı Veteranları , büyük Vatan Savaşı Veteranlarına eşdeğer verilen ve diğer devletlerin topraklarında savaş hareketi veteranları ve diğer devletlerindeki savaş hareketi, Büyük Vatan Savaşı yıllarında tıl ve kusursuz askeri hizmeti için eski SSR Birliği'nin ordeni ve madalyaları ile onurlandırılan, 22 Haziran 1941 9 Mayıs 1945 tarihleri arasında en az altı ay çalışmış (hizmeti gerçekleştirmiş) ve büyük Vatan Savaşı yıllarında tıl ve kusursuz askeri hizmeti için eski SSR Birliği'nin ordeni ve madalyaları ile onurlandırılmamış kişiler, engelli olanlar, ayrıca çocuktan başkasına olan engelliği olan kişi, engelli çocukların ebeveynlerinden biri, yeniden doğma kuruluşları için kayıtlı ve kayıtlı devlet sertifikaları ödeme bakımından serbest bırakılır.
- pivot: Destek belgeleri sunarken, Büyük Vatan Savaşı'nın, Büyük Vatan Savaşı'nın ve diğer devletlerin topraklarında savaş hareketlerinin veteranları, Büyük Vatan Savaşı yıllarında kahramanlık hizmetleri ve dürüstlüğü nedeniyle eski SSCB'nin Ordusuna ve madalyalarına layık görülmüş, 22 Haziran 1941'den 9 Mayıs 1945'e kadar en az altı ay çalışmış ve büyük Vatan Savaşı yıllarında kahramanlık hizmetleri ve dürüstlüğü nedeniyle eski SSCB'nin Ordusuna ve madalyalarına layık görülmemiş, engelli kişiler, ayrıca engelli çocukların ebeveynlerinden biri, engelli çocukların ebeveynleri ve engelli çocukların ebeveynlerinden biri yeniden doğma belgeleri ödemesinden muaf tutulurlar.
- human (batuhan): pivot
- J1 Gemini (judge undecided): round 1: Both translations are garbled, contain severe mistranslations, and cut off / distort the legal exemptions. / round 2: Both versions are heavily distorted machine-translation garble with severe lexical and grammatical errors.
- J2 Groq (judge undecided): round 1: Both miss many categories and distort facts. / round 2: Complex legal list; translations lose/alter many details.
- J3 Ollama (judge undecided): round 1: B, 'kayıtlı ve kayıtlı devlet sertifikaları' ifadesiyle daha doğru ve doğal bir tercih sunar. / round 2: B толық және дәл құрылымы бар, құрылымы жанжалық.

## LD059775LD

**Human:** direct  |  **J1 Gemini:** direct  |  **J2 Groq:** direct  |  **J3 Ollama:** review  |  **Council:** direct

- KK: Түсініктемелер кедендік құжатты жасау арқылы ресімделеді, оның нысанын Комиссия айқындайды.
- EN: Explanations shall be formalized through drawing up a customs document, the form of which is determined by the Commission.
- RU: Объяснения оформляются путём составления таможенного документа, форма которого определяется Комиссией.
- TR reference: Açıklamalar, şekli Komisyonca belirlenecek bir gümrük belgesi düzenlenerek resmileştirilir.
- direct: Açıklamalar, formunu belirleyen Komisyon tarafından belirlenen bir gümrük belgesinin oluşturulması ile düzenlenir.
- pivot: Açıklamalar, bir gümrük belgesinin hazırlanmasıyla hazırlanır.
- human (mert): direct
- J3 Ollama (judge undecided): round 1: B, 'bir gümrük belgesinin hazırlanmasıyla' деген қатысты дұрыс түсіндіреді. / round 2: B, gümrük belgesinin formunu belirleyen Komisyonu ifade eder.

## LD060841LD

**Human:** direct  |  **J1 Gemini:** direct  |  **J2 Groq:** review  |  **J3 Ollama:** review  |  **Council:** review

- KK: Патогенді биологиялық агенттермен жұмыс істеуге рұқсаттарды және оларға қосымшаларды беру, олардың қолданысын қайта бастау, қайта ресімдеу, қолданысын тоқтату қағидаларын әзірлейді және бекітеді.
- EN: Develops and approves rules for issuance, renewal, reissuance, and termination of permits for handling pathogenic biological agents and applications thereto.
- RU: Разрабатывает и утверждает правила выдачи, возобновления действия, переоформления, прекращения действия разрешений на обращение с патогенными биологическими агентами и приложений к ним.
- TR reference: Patojenik biyolojik ajanların ve bunlara yönelik uygulamaların işlenmesine ilişkin izinlerin verilmesi, yenilenmesi, yeniden verilmesi ve feshedilmesine ilişkin kuralları geliştirir ve onaylar.
- direct: Patogenik biyolojik ajanlarla çalışmak için izinler ve takviyeler vermek, kullanımlarını yeniden başlatmak, yeniden düzenlemek, kullanımını durdurmak için kuralları geliştirir ve onaylar.
- pivot: Patogenik biyolojik ajanlarla çalışmak, kullanımlarını yeniden başlatmak, yeniden düzenlemek ve durdurmak için izin ve katkı maddelerinin verilmesi için kurallar geliştirir ve onaylar.
- human (mert): direct
- J2 Groq (judge undecided): round 1: A includes both permits and annexes accurately. / round 2: Both convey permits and rules.
- J3 Ollama (judge undecided): round 1: B, 'izin ve katkı maddelerinin verilmesi' ifadesi daha net ve yasal bağlamı yansıtır. / round 2: B, "қолданысын қайта бастау" және "қайта ресімдеу" сөздерін дәл өткізді.

## LD063155LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** pivot  |  **J3 Ollama:** review  |  **Council:** pivot

- KK: Әрине, бұл жаңа тәсілдер мен жаңа әдістерді қажет етеді.
- EN: Of course, this will require new approaches and a new methodology.
- RU: Безусловно, это потребует новых подходов и новой методики.
- TR reference: Elbette bu yeni yaklaşımlar ve yeni bir metodoloji gerektirecektir.
- direct: Tabii ki bu yeni yöntemler ve yeni yöntemler gerektirir.
- pivot: Tabii ki bunun için yeni yaklaşımlar ve yeni yöntemler gerekmektedir.
- human (batuhan): pivot
- human (gorkem): pivot
- J3 Ollama (judge undecided): round 1: B, 'жаңа тәсілдер мен жаңа әдістерді қажет етеді' дәл және тәртіп бойынша жазылған. / round 2: Her iki çeviride de 'yeni yaklaşımlar ve yeni yöntemler' ifadesi kullanılmış.

## LD065109LD

**Human:** direct  |  **J1 Gemini:** direct  |  **J2 Groq:** direct  |  **J3 Ollama:** review  |  **Council:** direct

- KK: Тінту іздестіріліп жатқан адамды және адам мәйітін табу үшін жүргізілуі мүмкін.
- EN: Searches may be conducted to locate a wanted person and a human corpse.
- RU: Обыск может производиться для обнаружения разыскиваемого лица и трупа человека.
- TR reference: Aranan bir kişiyi ve bir insan cesedini bulmak için arama yapılabilir.
- direct: Aranan kişiyi ve bir cesedi bulmak için aramak yapılabilir.
- pivot: Arayan kişiyi ve bir cesedi bulmak için arama yapılabilir.
- human (zeynep): direct
- J3 Ollama (judge undecided): round 1: B, 'аранып' қатыспайды, өзінде қателік жоқ. / round 2: B, 'aramak yapılabilir' деген әдеттегі сөз тіркесін қолданады, ал A, 'arama yapılabilir' деген әдеттегі сөз тіркесін қолданады.

## LD066907LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** review  |  **J3 Ollama:** review  |  **Council:** review

- KK: Сондай-ақ үкіметтік емес ұйымдардың мәртебесі мен құқықтары туралы заңның әзірленуіне Үкіметтің өзі ұйытқы болуға тиіс.
- EN: The Government should also initiate the drafting of a law on the status and rights of non-governmental organizations.
- RU: Правительству также необходимо инициировать разработку закона о статусе и правах неправительственных организаций.
- TR reference: Hükümet aynı zamanda sivil toplum kuruluşlarının statüsü ve haklarına ilişkin bir yasa taslağının hazırlanmasına da başlamalıdır.
- direct: Ayrıca, Hükümet, sivil toplumların statüsü ve hakları ile ilgili yasaların hazırlanmasında da pay sahibi olmalıdır.
- pivot: Hükümetin kendisi de hükümet dışı kuruluşların statüsü ve hakları ile ilgili bir yasa hazırlanmasında yer almalıdır.
- human (gorkem): pivot
- J2 Groq (judge undecided): round 1: Both convey government’s role equally / round 2: B conveys required government participation more clearly.
- J3 Ollama (judge undecided): round 1: B, 'sivil toplumların' daha жақсы жасайды. / round 2: B daha doğal ve hukuki dilde ifade edilmiştir.

## LD069817LD

**Human:** pivot  |  **J1 Gemini:** review  |  **J2 Groq:** review  |  **J3 Ollama:** review  |  **Council:** review

- KK: Олар инспектормен немесе инспекцияның қандай да бір басқа қызметкерімен директор немесе басқа мекеме қызметкерлері болмаған кезде сөйлесуге құқығы болуы тиіс.
- EN: The prisoner shall have the opportunity to talk to the inspector or to any other inspecting officer without the director or other members of the staff being present.
- RU: Они должны иметь право говорить с инспектором или каким-либо другим сотрудником инспекции в отсутствие директора или других сотрудников заведения.
- TR reference: Mahkum, müdür veya personelin diğer üyeleri hazır bulunmaksızın, müfettişle veya herhangi bir teftiş memuruyla konuşma fırsatına sahip olacaktır.
- direct: Müfettiş veya başka bir müfettiş yokken, müfettiş veya başka bir müfettiş ile konuşma hakkına sahip olmalıdırlar.
- pivot: Müfettiş veya başka bir kurumun müdürünün yokluğunda müfettiş veya diğer herhangi bir müfettişle konuşma hakkına sahiptirler.
- human (mert): pivot
- J1 Gemini (judge undecided): round 1: Both fail significantly on who is absent (director or other staff vs inspector). / round 2: A mistakenly replaces the absence of the director with that of an inspector ('Müfettiş yokken'). B preserves the director.
- J2 Groq (judge undecided): round 1: Both miss director/employee condition / round 2: B better reflects right to speak when director absent.
- J3 Ollama (judge undecided): round 1: B, 'müfettiş veya başka bir müfettiş yokken' ifadesiyle daha doğal bir ifade sunar. / round 2: B, 'müfettiş veya diğer herhangi bir müfettişle' дәл қойылған, құқықтық мағынасы дәл қойылған.

## LD069917LD

**Human:** pivot  |  **J1 Gemini:** tie  |  **J2 Groq:** tie  |  **J3 Ollama:** pivot  |  **Council:** tie

- KK: Біз қазіргі қиындықты міндетті түрде еңсереміз.
- EN: We shall definitely overcome the current difficulties.
- RU: Текущие трудности мы обязательно преодолеем.
- TR reference: Mevcut zorlukları mutlaka aşacağız.
- direct: Şu anki zorluğu aşmak zorundayız.
- pivot: Şu anki zorluğun üstesinden gelmeliyiz.
- human (batuhan): pivot
- J1 Gemini (judge undecided): round 1: Both treat the certainty adverb 'міндетті түрде' as obligation modals ('zorundayız' / 'gelmeliyiz') instead of expressing certainty. / round 2: Both make the same error of translating 'міндетті түрде' as necessity/obligation rather than certainty ('kesinlikle/mutlaka').
- J2 Groq (judge undecided): round 1: Both convey obligation similarly. / round 2: Both change future certainty to a duty.

## LD070364LD

**Human:** pivot  |  **J1 Gemini:** review  |  **J2 Groq:** tie  |  **J3 Ollama:** review  |  **Council:** review

- KK: Кедендік декларациялануы осы бапқа сәйкес жүзеге асырылған тауарларды берудің мәлімделген кезеңі аяқталғаннан кейін декларант кеден органына Еуразиялық экономикалық одақтың кедендік аумағына тауарлар әкелінген беру кезеңі аяқталған күннен кейінгі күннен бастап бір айдан кешіктірмейтін мерзімде тауарларға арналған декларацияда мәлімделген мәліметтерді өзгерту (толықтыру) арқылы жетіспейтін мәліметтерді, сондай-ақ тауарлардың іс жүзіндегі саны туралы мәліметтерді ұсынуға міндетті.
- EN: After the end of the declared period for delivery of goods, the customs declaration of which was carried out in accordance with this article, the declarant shall be obliged to provide the customs authority with the missing information, as well as information on the actual quantity of goods by changing (supplementing) the information declared in the declaration of goods, not later than one month from the day following the day of the end of the delivery period during which the goods were imported into the customs territory of the Eurasian Economic Union.
- RU: После окончания заявленного периода поставки товаров, таможенное декларирование которых осуществлялось в соответствии с настоящей статьёй, декларант обязан представить таможенному органу недостающие сведения, а также сведения о фактическом количестве товаров путём изменения (дополнения) сведений, заявленных в декларации на товары, в срок не позднее одного месяца со дня, следующего за днём окончания периода поставки, в течение которого товары ввозились на таможенную территорию Евразийского экономического союза.
- TR reference: Gümrük beyannamesi bu maddeye uygun olarak düzenlenen malların teslimi için beyan edilen sürenin bitiminden sonra, beyan sahibi eksik bilgileri ve malların fiili miktarına ilişkin bilgileri gümrük idaresine vermekle yükümlüdür. malların Avrasya Ekonomik Birliği gümrük bölgesine ithal edildiği teslimat süresinin bitimini takip eden günden itibaren en geç bir ay içinde, mal beyanında beyan edilen bilgileri değiştirerek (ekleyerek) malları teslim edebilir.
- direct: Gümrük deklarasyonu , bu maddeye uygun olarak gerçekleştirilen malların teslim edilmesinin bildirilen dönemi sona erdikten sonra , deklarant , bir aylık bir süre içinde , malların Avrupa Ekonomik Birliği'nin gümrük bölgesine malların teslim edilmesi dönemi sona erdikinden sonraki tarihten itibaren , mallar için deklarasyonda bildirilen bilgileri değiştirerek (tamamen) eksik olan bilgileri , ayrıca malların gerçek sayısı hakkındaki bilgileri , gümrük organına sunmak zorundadır .
- pivot: Bu maddeye uygun olarak gümrük açıklaması yapılmış olan malların açıklanan teslimat süresi sona erdikten sonra , belge veren , mallar için açıklamada açıklanan verileri , ayrıca malların gerçek sayısı hakkındaki verileri değiştirerek (tam olarak) eksik olan verileri , Avrupa Ekonomik Birliği'nin gümrük bölgesine malların teslimat süresi sona erdikten sonraki tarihten itibaren en geç bir aylık bir süre içinde gümrük otoritesine sunmak zorundadır .
- human (mert): pivot
- J1 Gemini (judge undecided): round 1: Although both mistranslate 'Еуразиялық' as 'Avrupa', A preserves the grammatical relations and meaning, while B severely scrambles the text. / round 2: Both translations incorrectly translate Eurasian Economic Union as European Economic Union and suffer from poor structure.
- J2 Groq (judge undecided): round 1: Both retain the deadline and amendment requirement. / round 2: Both convey similar deadline and amendment obligations.
- J3 Ollama (judge undecided): round 1: B нұсқасы түсінікті және тілдік қателіктері жоқ. / round 2: Her iki çeviride önemli detaylar doğru şekilde aktarılmıştır.

## LD072482LD

**Human:** pivot  |  **J1 Gemini:** pivot  |  **J2 Groq:** review  |  **J3 Ollama:** pivot  |  **Council:** pivot

- KK: Жаңа 95 қағида 1977 жылғы 13 мамырдағы Қарарындағы 2076 Экономикалық және Әлеуметтік Кеңестің қаулысына сәйкес қосылды.
- EN: A new rule, Rule 95, was incorporated by regulation of the Economic and Social Council in its resolution 2076 (LXII) of May 13, 1977.
- RU: Новое правило, правило 95, было включено согласно постановлению Экономического и Социального Совета, содержащемуся в его резолюции 2076 (LXII) от 13 мая 1977 года.
- TR reference: Yeni bir kural olan Kural 95, Ekonomik ve Sosyal Konseyin 13 Mayıs 1977 tarihli 2076 (LXII) sayılı kararında yer aldı.
- direct: Yeni 95 kural, 13 Mayıs 1977 tarihli 2076 Ekonomik ve Sosyal Konseyin kararına uygun olarak eklenmiştir.
- pivot: Yeni 95 kural, 13 Mayıs 1977 tarihli Ekonomik ve Sosyal Konseyin 2076 sayılı kararı doğrultusunda eklendi.
- human (zeynep): pivot
- J2 Groq (judge undecided): round 1: Both convey addition per decision / round 2: Accurately reflects resolution reference, more natural.

