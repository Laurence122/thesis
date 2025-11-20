import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'text_to_speech.settings')
django.setup()

from authentication.models import CustomUser, ReadingMaterial

# Define the reading materials data
materials_data = [
    {
        'title': 'My Red Ball',
        'content': 'I have a red ball.\nI play with it every day.\nI throw it high in the sky.\nThe ball makes me happy.',
        'language': 'en',
        'grade_level': '1',
        'course': '',
    },
    {
        'title': 'Ang Halamang Sunflower',
        'content': 'May sunflower si Ben sa bakuran.\nAraw-araw niya itong dinidiligan.\nLumaki ang halaman at nagkaroon ng malaking bulaklak.\nMasaya si Ben dahil nagtagumpay siyang magtanim.',
        'language': 'tl',
        'grade_level': '2',
        'course': '',
    },
    {
        'title': 'The Little Bird',
        'content': 'A little bird sits on a tree.\nIt sings a sweet song every morning.\nMia likes to listen to the bird.\nThe bird makes the morning bright.',
        'language': 'en',
        'grade_level': '2',
        'course': '',
    },
    {
        'title': 'Ang Matulunging Magkapatid',
        'content': 'Sina Anna at Mark ay magkapatid.\nTinulungan nila ang kanilang nanay sa paglilinis ng bahay.\nSi Anna ay nagwalis habang si Mark ay nagpunas ng mesa.\nNaging masaya ang kanilang nanay dahil mababait silang magkapatid.',
        'language': 'tl',
        'grade_level': '3',
        'course': '',
    },
    {
        'title': 'The Rainy Day',
        'content': 'It was raining outside.\nLiam stayed indoors and read a book.\nHe learned about planets and stars.\nEven though it rained, his day was fun and full of learning.',
        'language': 'en',
        'grade_level': '3',
        'course': '',
    },
    {
        'title': 'Ang Lihim ng Lumang Kahoy',
        'content': 'Sa tabi ng ilog ay may lumang kahoy.\nSabi ng matatanda, may kuweba raw sa ilalim nito.\nIsang araw, nakita ni Rosa ang maliit na butas.\nNang sinilip niya ito, nakita niya ang mga makukulay na bato.\nNatuwa siya sa kanyang bagong tuklas.',
        'language': 'tl',
        'grade_level': '4',
        'course': '',
    },
    {
        'title': 'The Lost Map',
        'content': 'Jake found an old map in the attic.\nIt showed a trail leading to a hidden spot in the forest.\nHe followed the map and discovered a small waterfall.\nHe felt proud of his adventure.',
        'language': 'en',
        'grade_level': '4',
        'course': '',
    },
    {
        'title': 'Ang Bayaning Magsasaka',
        'content': 'Si Mang Pedro ay isang masipag na magsasaka.\nGumigising siya nang maaga upang alagaan ang kanyang mga tanim.\nDahil sa kanyang pagsisikap, maraming pamilya ang nagkakaroon ng masustansyang gulay.\nTunay siyang bayani ng bayan.',
        'language': 'tl',
        'grade_level': '5',
        'course': '',
    },
    {
        'title': 'The Science Fair Project',
        'content': 'Ella and her friend Sam created a volcano model.\nThey studied chemical reactions and practiced their presentation.\nDuring the science fair, their volcano erupted perfectly.\nThey won first place and learned the joy of teamwork.',
        'language': 'en',
        'grade_level': '5',
        'course': '',
    },
    {
        'title': 'Ang Paglalakbay Patungo sa Pangarap',
        'content': 'Si Karen ay nangangarap maging inhinyero.\nMahilig siyang gumawa ng maliliit na robot mula sa lumang laruan.\nSumali siya sa isang kompetisyon at ipinakita ang kanyang imbensyon.\nBagama’t hindi siya nanalo, nagpatuloy siya sa pag-aaral.\nAlam niyang darating ang araw na maaabot niya ang kanyang pangarap.',
        'language': 'tl',
        'grade_level': '6',
        'course': '',
    },
    {
        'title': 'The Island Adventure',
        'content': 'A group of students joined an environmental camp on an island.\nThey learned about marine life, cleaned beaches, and planted trees.\nThrough teamwork, they realized the importance of protecting nature.\nTheir experience inspired them to become young environmental heroes.',
        'language': 'en',
        'grade_level': '6',
        'course': '',
    },
]

# Get or create a student user for uploaded_by
try:
    user = CustomUser.objects.filter(role='student').first()
    if not user:
        user = CustomUser.objects.create_user(username='student', password='password123', role='student')
        print("Created student user.")
    else:
        print("Using existing student user.")
except Exception as e:
    print(f"Error with user: {e}")
    exit(1)

# Populate the materials
for data in materials_data:
    material, created = ReadingMaterial.objects.get_or_create(
        title=data['title'],
        defaults={
            'content': data['content'],
            'language': data['language'],
            'course': data['course'],
            'grade_level': data['grade_level'],
            'uploaded_by': user,
        }
    )
    if created:
        print(f"Created: {material.title}")
    else:
        print(f"Already exists: {material.title}")

print("Population complete.")
