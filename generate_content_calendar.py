"""
Instagram Content Calendar Generator for @ideleo007 (SEO & Viral Reach Edition)
------------------------------------------------------------------------------
Generates 1 Full Year (365 days x 8 posts/day = 2,920 posts) at 8 distinct times (IST):
  Slot 1 - 09:00 AM : Educational Carousels (8 slides)
  Slot 2 - 11:00 AM : Quotes & Motivation
  Slot 3 - 01:00 PM : Memes & Relatable Humor
  Slot 4 - 03:00 PM : Fashion, Travel & Aesthetic
  Slot 5 - 05:30 PM : Educational Carousels (8 slides)
  Slot 6 - 07:00 PM : Quotes & Motivation
  Slot 7 - 08:30 PM : Memes & Relatable Humor
  Slot 8 - 10:00 PM : Fashion, Travel & Aesthetic

SEO & Anti-Spam Design:
  - Search-indexed first line with high-intent keywords (India 18-30 & global)
  - Clean, non-truncated titles (no 'Vol. 2' or '...' cutoffs)
  - Rotating opening angles, CTAs & 9 laser-targeted hashtags (2 broad + 4 niche + 2 low-comp + 1 branded)
  - Keyword-rich alt_text for Instagram Search & accessibility
"""

import argparse
import csv
import json
import os
from datetime import datetime, timedelta, timezone

from content_catalogs import (
    EDUCATIONAL_CAROUSELS,
    FASHION_TRAVEL_AESTHETIC,
    MEMES_HUMOR,
    QUOTES_MOTIVATION,
)

DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(DIR, "posts_database.json")
CSV_FILE = os.path.join(DIR, "schedule_ready.csv")

IST = timezone(timedelta(hours=5, minutes=30))

DAILY_SCHEDULE = [
    (1, "09:00 AM", "09:00", "educational_carousel", "s1"),
    (2, "11:00 AM", "11:00", "quotes_motivation", "s2"),
    (3, "01:00 PM", "13:00", "memes_humor", "s3"),
    (4, "03:00 PM", "15:00", "fashion_travel_aesthetic", "s4"),
    (5, "05:30 PM", "17:30", "educational_carousel", "s5"),
    (6, "07:00 PM", "19:00", "quotes_motivation", "s6"),
    (7, "08:30 PM", "20:30", "memes_humor", "s7"),
    (8, "10:00 PM", "22:00", "fashion_travel_aesthetic", "s8"),
]

# High-signal rotating 9-tag pools per subtopic (avoids repetitive spam patterns)
TAG_POOLS = {
    "Finance Tips": [
        "#PersonalFinance #MoneyTips #FinanceTipsIndia #InvestingForBeginners #WealthBuilding #SalaryManagement #SIPInvesting #SmartMoneyHabits #iDeLeo007",
        "#FinancialLiteracy #MoneyManagement #YoungInvestorsIndia #BudgetingTips #CompoundInterest #CreditScoreIndia #SaveMoneySmart #WealthMindset #iDeLeoDaily",
        "#PersonalFinanceIndia #MoneyHabitsInYour20s #FinancialFreedom #MutualFundsIndia #EmergencyFund #SmartSpending #AdultingFinance #MoneyNotes #iDeLeo007",
    ],
    "Study Notes": [
        "#StudyTips #ActiveRecall #ExamPrepIndia #StudentProductivity #StudyNotes #SpacedRepetition #StudySmart #CollegeLifeIndia #iDeLeo007",
        "#StudyMotivation #FinalsPrep #DeepWork #FocusHacks #StudentSuccess #NoteTakingTips #ExamStrategy #StudySystems #iDeLeoDaily",
        "#CollegeTips #ProductivityForStudents #MemoryHacks #ExamSeason #SmartStudying #TimeManagement #StudyRoutine #AcademicGrowth #iDeLeo007",
    ],
    "Career Advice": [
        "#CareerAdvice #JobSearchIndia #ResumeTips #CareerGrowth #InterviewPrep #FreshersJobs #SalaryNegotiation #PersonalBranding #iDeLeo007",
        "#CareerTips #ATSResume #LinkedInNetworking #JobHuntTips #CorporateGrowth #FirstJobTips #ColdDMTemplate #WorkAdvice #iDeLeoDaily",
        "#ProfessionalGrowth #JobSwitchIndia #PortfolioTips #WorkplaceSuccess #CareerPlaybook #NetworkingSkills #OfferNegotiation #SkillBuilding #iDeLeo007",
    ],
    "Tech Tricks": [
        "#TechTips #ProductivityHacks #AITools #WorkSmarter #ShortcutKeys #PromptEngineering #DigitalSkills #UsefulWebsites #iDeLeo007",
        "#TechTricks #AutomationTips #FreeWebsites #WorkflowHacks #CodingForBeginners #KeyboardShortcuts #SmartWork #TechFindsIndia #iDeLeoDaily",
        "#DigitalProductivity #LearnTech #AICheatingSheet #GoogleSearchTricks #CreatorTools #StudentTech #EfficiencyHacks #TechNotes #iDeLeo007",
    ],
    "5 Mistakes to Avoid": [
        "#SelfImprovement #ProductivityTips #HealthyHabits #CareerMistakes #PersonalGrowth #MorningRoutine #CommunicationSkills #LifeLessons #iDeLeo007",
        "#MindsetUpgrade #HabitBuilding #DailyHabits #LearnToCode #WorkplaceWisdom #ConfidenceTips #FocusMatters #MistakesToAvoid #iDeLeoDaily",
        "#GrowthMindset #SoftSkillsIndia #TimeManagement #BurnoutPrevention #SmartChoices #SelfDevelopment #DailyChecklist #BetterEveryDay #iDeLeo007",
    ],
    "Mindset": [
        "#MindsetQuotes #GrowthMindset #DailyMotivation #SelfGrowth #MentalClarity #InnerPeace #OvercomingFear #MindsetShift #iDeLeo007",
        "#PositiveMindset #SelfWorth #Perspective #QuietConfidence #EmotionalResilience #MindfulnessDaily #CompareLess #PersonalEvolution #iDeLeoDaily",
        "#WisdomQuotes #SelfRespect #FocusOnYourself #HealingMindset #CalmMind #DailyReminder #MindsetMatters #GrowthQuotes #iDeLeo007",
    ],
    "Motivation": [
        "#MotivationDaily #DisciplineOverMotivation #ConsistencyIsKey #SuccessMindset #GoalSetting #KeepGoing #HabitBuilding #FocusOnGoals #iDeLeo007",
        "#DailyInspiration #QuietGrind #HardWorkPaysOff #SelfMastery #FutureYou #StartNow #ActionTaker #MotivationIndia #iDeLeoDaily",
        "#DailyQuote #StayConsistent #ProcessOverOutcome #CreativeMindset #BeBrave #DailyFocus #WorkEthic #DreamAndBuild #iDeLeo007",
    ],
    "Relationships": [
        "#RelationshipQuotes #HealthyLove #EmotionalMaturity #HealthyBoundaries #PeaceOfMind #RelationshipAdvice #GreenFlags #MindfulLove #iDeLeo007",
        "#LoveAndPeace #CommunicationSkills #RealFriends #LoyaltyMatters #SelfLoveDaily #RelationshipWisdom #Standards #CircleOfTrust #iDeLeoDaily",
        "#EmotionalSafety #ActionsSpeakLouder #ProtectYourPeace #DatingAdvice #FriendshipGoals #HealthyCircle #RespectYourself #Connection #iDeLeo007",
    ],
    "Work Life": [
        "#WorkMemes #CorporateHumor #OfficeLife #WFHMemes #RelatableWork #CorporateIndia #MeetingHumor #9to5Life #iDeLeo007",
        "#OfficeMemes #WorkBestie #SlackHumor #FridayVibes #TechHumor #EmailMemes #CorporateSurvival #DailyLaughs #iDeLeoDaily",
        "#RelatableMemes #WorkHumor #MondayMood #RemoteWorkLife #DeveloperHumor #JobHumor #OfficeComedy #FunnyPosts #iDeLeo007",
    ],
    "College & Exams": [
        "#CollegeMemes #ExamSeason #StudentHumor #UniLife #CollegeLifeIndia #ExamMemes #Procrastination #StudyMemes #iDeLeo007",
        "#StudentProblems #GroupProjectMemes #FinalsHumor #EngineeringMemes #SemesterArc #CampusHumor #BackToCollege #RelatableStudent #iDeLeoDaily",
        "#UniversityHumor #ExamWeek #CollegeFriends #NightBeforeExam #StudyStruggles #FunnyStudent #DailyMemes #StudentLifeIndia #iDeLeo007",
    ],
    "Everyday Life": [
        "#RelatableMemes #EverydayHumor #FunnyMemes #DailyLaughs #IntrovertHumor #TextingMemes #SleepSchedule #IndianMemes #iDeLeo007",
        "#MemesDaily #AdultingHumor #ShoppingMath #LateNightThoughts #AlarmMemes #RelatableContent #ComedyPosts #TagAFriend #iDeLeoDaily",
        "#RelatableAF #FunnyTweets #MidnightSnack #BadTexter #WeekendMood #DailyHumor #LifeMemes #ShareThisMeme #iDeLeo007",
    ],
    "Relationships_meme": [
        "#RelationshipMemes #BestFriendMemes #ReelShare #LoveLanguage #CoupleHumor #BestieVibes #DMMemes #RelatableMemes #iDeLeo007",
        "#DatingHumor #FoodieMemes #TagSomeone #FriendMemes #DinnerLoop #WeekendPlans #ComedyDaily #BestFriendsForever #iDeLeoDaily",
    ],
    "Outfit Ideas": [
        "#OutfitIdeas #CapsuleWardrobe #MinimalistFashion #NeutralStyle #OOTDIndia #CleanFitCheck #StreetStyle #MenswearInspo #iDeLeo007",
        "#MinimalStyle #EffortlessStyle #WarmNeutrals #SmartCasualFit #LookbookDaily #EverydayStyle #FashionInspo #TimelessWardrobe #iDeLeoDaily",
        "#AestheticOutfit #TravelOutfit #MonochromeStyle #EarthyTones #LayeringGuide #CleanAesthetic #WardrobeStaples #StyleTips #iDeLeo007",
    ],
    "Travel Spots": [
        "#TravelAesthetic #SlowTravel #BucketListTravel #FilmPhotography #Wanderlust #GoldenHourTravel #AestheticTravel #TravelInspo #iDeLeo007",
        "#TravelPhotography #ScenicDestinations #MorningLight #TravelIndia #WorldTravel #CohesiveFeed #TravelDiaries #ExploreMore #iDeLeoDaily",
        "#HiddenGems #TravelGoals #Portra400Tone #ArchitectureTravel #MountainViews #CoastalAesthetic #TravelMoodboard #DreamTrip #iDeLeo007",
    ],
    "Lifestyle Aesthetic": [
        "#AestheticLifestyle #SlowLiving #SundayReset #CozyVibes #WarmAesthetic #MinimalistLife #MorningRitual #CohesiveFeed #iDeLeo007",
        "#DeskSetup #WarmLighting #MatchaMorning #AnalogMornings #CozyEvening #FeedGoals #CreatorAesthetic #IntentionalLiving #iDeLeoDaily",
        "#WarmToneFeed #LifestyleInspo #ColorPalette #MinimalDesk #CalmMornings #VisualBranding #35mmFilmVibe #WeekendReset #iDeLeo007",
    ],
}

CAROUSEL_ANGLES = [
    "Save this guide",
    "Practical breakdown",
    "Step-by-step playbook",
    "Quick reminder",
    "Bookmark for later",
    "2026 checklist",
]

QUOTE_TITLES = [
    "Start Before You Feel Ready",
    "Quiet Consistency Wins",
    "Choose Emotional Safety",
    "Stop Shrinking Yourself",
    "Stay Consistent on Hard Days",
    "Listen Without Defending",
    "Never Compare Your Timeline",
    "Discipline Over Instant Comfort",
    "Protect Your True Circle",
    "Rejection Is Redirection",
    "Boundaries Teach Respect",
    "Rest Is Part of Work",
    "Stop Fearing Judgment",
    "Effort Shows the Truth",
    "Protect Your Inner Peace",
    "Romanticize the Quiet Work",
]

MEME_TITLES = [
    "45-Minute Meeting vs 2-Line Slack",
    "5 AM Study Plan vs 8:42 AM Reality",
    "Opening the Fridge 4 Times at 2 AM",
    "Sending 14 Reels Is My Love Language",
    "Easy Lecture Slides vs Impossible Exam",
    "Monday 9 AM vs Friday 4:58 PM Ping",
    "Replying in Your Head and Forgetting",
    "'Anywhere Is Fine' Dinner Loop",
    "Snoozing 6 Alarms in My Sleep",
    "College Group Project Math",
    "Corporate Email Polite Translation",
    "Online Cart Shipping Fee Math",
    "Quick 5-Minute Call That Lasts 47 Min",
    "Week 1 vs Week 11 of the Semester",
]


def _pick_tags(subtopic: str, pillar_key: str, edition: int) -> str:
    key = "Relationships_meme" if (pillar_key == "memes_humor" and subtopic == "Relationships") else subtopic
    pool = TAG_POOLS.get(key, [f"#DailyInspo #ExplorePage #IndiaCreators #ContentDaily #iDeLeo007"])
    return pool[(edition - 1) % len(pool)]


def build_carousel_post(item: dict, post_id: str, day_num: int, date_str: str, slot_num: int, time_str: str, time_24: str, edition: int) -> dict:
    angle = CAROUSEL_ANGLES[(edition - 1) % len(CAROUSEL_ANGLES)]
    tags = _pick_tags(item["subtopic"], "educational_carousel", edition)
    bullets = "\n".join(f"{i}. {title}: {body}" for i, (title, body) in enumerate(item["slides"], 1))
    seo_line = item["seo_first_line"] if edition == 1 else f"[{angle}] {item['seo_first_line']}"
    caption = (
        f"{seo_line}\n\n"
        f"{item['hook']}\n\n"
        f"{bullets}\n\n"
        f"Which point hit closest (1–5)? Drop it below 👇\n\n"
        f"👉 {item['cta']}\n\n"
        f"{tags}"
    )
    clean_title = item["title"] if edition == 1 else f"{item['title']} — {angle}"
    return {
        "id": post_id,
        "day_number": day_num,
        "date": date_str,
        "slot_num": slot_num,
        "time": time_str,
        "time_24": time_24,
        "slot": f"Slot {slot_num} ({time_str})",
        "slot_key": f"slot_{slot_num}",
        "pillar_key": "educational_carousel",
        "pillar": "Educational Carousels",
        "subtopic": item["subtopic"],
        "media_type": "CAROUSEL",
        "topic": clean_title,
        "caption": caption,
        "hashtags": tags,
        "alt_text": item["alt_text"],
        "render_data": {
            "accent": item["accent"],
            "subtopic": item["subtopic"],
            "title": item["title"],
            "hook": item["hook"],
            "slides": item["slides"],
            "cta": item["cta"],
            "edition": edition,
        },
        "image_files": [f"images/{post_id}_slide_{i}.png" for i in range(1, 9)],
    }


def build_quote_post(item: dict, idx: int, post_id: str, day_num: int, date_str: str, slot_num: int, time_str: str, time_24: str, edition: int) -> dict:
    themes = ["warm_paper", "midnight_gold", "sage_linen", "terracotta"]
    theme = item["theme"] if edition == 1 else themes[(themes.index(item["theme"]) + edition - 1) % len(themes)]
    tags = _pick_tags(item["subtopic"], "quotes_motivation", edition)
    base_title = QUOTE_TITLES[idx % len(QUOTE_TITLES)]
    quote_ctas = [
        "Save this for tough days & follow @ideleo007 for daily clarity.",
        "Share to your Story if someone needs this reminder today — follow @ideleo007.",
        "Bookmark this mindset note & follow @ideleo007 for daily inspiration.",
    ]
    cta = quote_ctas[(edition - 1) % len(quote_ctas)]
    caption = (
        f"{item['seo_first_line']}\n\n"
        f"\"{item['quote']}\"\n\n"
        f"{item['sub_caption']}\n\n"
        f"{cta}\n\n"
        f"{tags}"
    )
    return {
        "id": post_id,
        "day_number": day_num,
        "date": date_str,
        "slot_num": slot_num,
        "time": time_str,
        "time_24": time_24,
        "slot": f"Slot {slot_num} ({time_str})",
        "slot_key": f"slot_{slot_num}",
        "pillar_key": "quotes_motivation",
        "pillar": "Quotes & Motivation",
        "subtopic": item["subtopic"],
        "media_type": "IMAGE",
        "topic": f"{base_title} | {item['subtopic']} Quote",
        "caption": caption,
        "hashtags": tags,
        "alt_text": item["alt_text"],
        "render_data": {
            "subtopic": item["subtopic"],
            "theme": theme,
            "quote": item["quote"],
            "author": item["author"],
            "sub_caption": item["sub_caption"],
            "edition": edition,
        },
        "image_files": [f"images/{post_id}.png"],
    }


def build_meme_post(item: dict, idx: int, post_id: str, day_num: int, date_str: str, slot_num: int, time_str: str, time_24: str, edition: int) -> dict:
    tags = _pick_tags(item["subtopic"], "memes_humor", edition)
    base_title = MEME_TITLES[idx % len(MEME_TITLES)]
    meme_ctas = [
        "Send to 1 friend who relates & follow @ideleo007 for daily laughs.",
        "Tag your friend in the comments 😂 Follow @ideleo007 for relatable humor.",
        "Share this to your Story if this happened to you this week — @ideleo007.",
    ]
    cta = meme_ctas[(edition - 1) % len(meme_ctas)]
    caption = (
        f"{item['seo_first_line']}\n\n"
        f"{item['caption']}\n\n"
        f"{cta}\n\n"
        f"{tags}"
    )
    return {
        "id": post_id,
        "day_number": day_num,
        "date": date_str,
        "slot_num": slot_num,
        "time": time_str,
        "time_24": time_24,
        "slot": f"Slot {slot_num} ({time_str})",
        "slot_key": f"slot_{slot_num}",
        "pillar_key": "memes_humor",
        "pillar": "Memes & Relatable Humor",
        "subtopic": item["subtopic"],
        "media_type": "IMAGE",
        "topic": f"{base_title} | {item['subtopic']}",
        "caption": caption,
        "hashtags": tags,
        "alt_text": item["alt_text"],
        "render_data": {
            **item,
            "edition": edition,
        },
        "image_files": [f"images/{post_id}.png"],
    }


def build_aesthetic_post(item: dict, post_id: str, day_num: int, date_str: str, slot_num: int, time_str: str, time_24: str, edition: int) -> dict:
    tags = _pick_tags(item["subtopic"], "fashion_travel_aesthetic", edition)
    aes_ctas = [
        "Save this inspo & follow @ideleo007 for cohesive daily aesthetics.",
        "Bookmark for your moodboard & follow @ideleo007 for outfits and travel.",
        "Save this look & follow @ideleo007 for warm-film feed curation.",
    ]
    cta = aes_ctas[(edition - 1) % len(aes_ctas)]
    caption = (
        f"{item['seo_first_line']}\n\n"
        f"{item['caption']}\n\n"
        f"Feed Palette: {' • '.join(item['notes'])}\n"
        f"{cta}\n\n"
        f"{tags}"
    )
    return {
        "id": post_id,
        "day_number": day_num,
        "date": date_str,
        "slot_num": slot_num,
        "time": time_str,
        "time_24": time_24,
        "slot": f"Slot {slot_num} ({time_str})",
        "slot_key": f"slot_{slot_num}",
        "pillar_key": "fashion_travel_aesthetic",
        "pillar": "Fashion, Travel & Aesthetic",
        "subtopic": item["subtopic"],
        "media_type": "IMAGE",
        "topic": f"{item['title']} | {item['subtopic']}",
        "caption": caption,
        "hashtags": tags,
        "alt_text": item["alt_text"],
        "render_data": {
            **item,
            "edition": edition,
        },
        "image_files": [f"images/{post_id}.png"],
    }


def generate_calendar(start_date_str: str, total_days: int) -> list:
    start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
    posts = []
    indices = {
        "educational_carousel": 0,
        "quotes_motivation": 0,
        "memes_humor": 0,
        "fashion_travel_aesthetic": 0,
    }

    for day_idx in range(total_days):
        cur_date = start_date + timedelta(days=day_idx)
        date_str = cur_date.strftime("%Y-%m-%d")
        day_num = day_idx + 1

        for slot_num, time_str, time_24, pillar_key, code in DAILY_SCHEDULE:
            idx = indices[pillar_key]
            post_id = f"ig_d{day_num:03d}_{code}"

            if pillar_key == "educational_carousel":
                item = EDUCATIONAL_CAROUSELS[idx % len(EDUCATIONAL_CAROUSELS)]
                ed = (idx // len(EDUCATIONAL_CAROUSELS)) + 1
                posts.append(build_carousel_post(item, post_id, day_num, date_str, slot_num, time_str, time_24, ed))
            elif pillar_key == "quotes_motivation":
                q_idx = idx % len(QUOTES_MOTIVATION)
                item = QUOTES_MOTIVATION[q_idx]
                ed = (idx // len(QUOTES_MOTIVATION)) + 1
                posts.append(build_quote_post(item, q_idx, post_id, day_num, date_str, slot_num, time_str, time_24, ed))
            elif pillar_key == "memes_humor":
                m_idx = idx % len(MEMES_HUMOR)
                item = MEMES_HUMOR[m_idx]
                ed = (idx // len(MEMES_HUMOR)) + 1
                posts.append(build_meme_post(item, m_idx, post_id, day_num, date_str, slot_num, time_str, time_24, ed))
            else:
                item = FASHION_TRAVEL_AESTHETIC[idx % len(FASHION_TRAVEL_AESTHETIC)]
                ed = (idx // len(FASHION_TRAVEL_AESTHETIC)) + 1
                posts.append(build_aesthetic_post(item, post_id, day_num, date_str, slot_num, time_str, time_24, ed))

            indices[pillar_key] += 1

    return posts


def main():
    parser = argparse.ArgumentParser(description="Generate 1-Year Instagram 8-posts/day SEO content calendar.")
    parser.add_argument("--days", type=int, default=365, help="Number of days to generate (default: 365 = 2,920 posts)")
    parser.add_argument("--start-date", type=str, default=datetime.now(IST).strftime("%Y-%m-%d"), help="YYYY-MM-DD")
    args = parser.parse_args()

    posts = generate_calendar(args.start_date, args.days)

    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(posts, f, indent=2, ensure_ascii=False)

    with open(CSV_FILE, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Day", "Date", "Slot", "Time", "Pillar", "Subtopic", "MediaType", "Topic", "Caption", "AltText", "ImageFiles"])
        for p in posts:
            writer.writerow([
                p["id"], p["day_number"], p["date"], p["slot_num"], p["time"],
                p["pillar"], p["subtopic"], p["media_type"], p["topic"],
                p["caption"], p.get("alt_text", ""), ";".join(p["image_files"])
            ])

    print(f"Generated {len(posts)} SEO-optimized Instagram posts ({args.days} days x 8 distinct times/day) for @ideleo007.")


if __name__ == "__main__":
    main()
