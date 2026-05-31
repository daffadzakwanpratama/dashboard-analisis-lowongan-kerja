import os
import random
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Inisialisasi seed untuk reproduktifitas
random.seed(42)
np.random.seed(42)

# Konfigurasi data simulasi
N_LISTINGS = 1500

companies = [
    # Tech Unicorn & Startups
    "Tokopedia", "Gojek", "Traveloka", "Bukalapak", "Blibli", "Ruangguru", 
    "Halodoc", "Kopi Kenangan", "Bibit", "Ajaib", "eFishery", "Xendit", "Midtrans",
    # Enterprise & Banking
    "BCA", "Bank Mandiri", "BRI", "BNI", "Telkom Indonesia", "Indosat Ooredoo", "Astra International",
    # Retail, E-Commerce, Logistics
    "Shopee Indonesia", "Lazada Indonesia", "Grab Indonesia", "J&T Express", "SiCepat", "Kawan Lama Group"
]

industries = {
    "Tokopedia": "E-Commerce",
    "Gojek": "Ride-Hailing & Tech",
    "Traveloka": "Travel & FinTech",
    "Bukalapak": "E-Commerce",
    "Blibli": "E-Commerce",
    "Ruangguru": "EdTech",
    "Halodoc": "HealthTech",
    "Kopi Kenangan": "F&B / Retail",
    "Bibit": "FinTech",
    "Ajaib": "FinTech",
    "eFishery": "AgriTech",
    "Xendit": "FinTech",
    "Midtrans": "FinTech",
    "BCA": "Banking & Finance",
    "Bank Mandiri": "Banking & Finance",
    "BRI": "Banking & Finance",
    "BNI": "Banking & Finance",
    "Telkom Indonesia": "Telecommunication",
    "Indosat Ooredoo": "Telecommunication",
    "Astra International": "Conglomerate / Automotive",
    "Shopee Indonesia": "E-Commerce",
    "Lazada Indonesia": "E-Commerce",
    "Grab Indonesia": "Ride-Hailing & Tech",
    "J&T Express": "Logistics & Supply Chain",
    "SiCepat": "Logistics & Supply Chain",
    "Kawan Lama Group": "Retail & Distribution"
}

job_categories = {
    "Software Engineering": [
        "Backend Developer", "Frontend Developer", "Fullstack Developer", 
        "Mobile Developer (iOS/Android)", "DevOps Engineer", "QA Automation Engineer"
    ],
    "Data & Analytics": [
        "Data Analyst", "Data Scientist", "Data Engineer", "Machine Learning Engineer"
    ],
    "Product & Design": [
        "Product Manager", "UI/UX Designer", "Product Researcher", "Technical Product Manager"
    ],
    "Marketing & Growth": [
        "Digital Marketing Specialist", "SEO Specialist", "Social Media Manager", "Growth Lead"
    ]
}

skills_pool = {
    "Backend Developer": ["Go", "Python", "Node.js", "Java", "SQL", "PostgreSQL", "Docker", "Kubernetes", "Redis", "REST API", "Microservices", "Git"],
    "Frontend Developer": ["React", "JavaScript", "TypeScript", "HTML", "CSS", "Vue.js", "TailwindCSS", "Next.js", "Git", "Webpack", "UI/UX Concept"],
    "Fullstack Developer": ["React", "Node.js", "TypeScript", "JavaScript", "Python", "SQL", "Docker", "REST API", "Git", "PostgreSQL", "CSS"],
    "Mobile Developer (iOS/Android)": ["Flutter", "React Native", "Kotlin", "Swift", "Dart", "Android SDK", "iOS SDK", "Firebase", "Git", "REST API"],
    "DevOps Engineer": ["AWS", "Docker", "Kubernetes", "CI/CD", "Jenkins", "Terraform", "Linux", "Bash", "Python", "Git", "Nginx", "Prometheus"],
    "QA Automation Engineer": ["Selenium", "Cypress", "Python", "JavaScript", "SQL", "Git", "Postman", "API Testing", "Jira", "Automation Testing"],
    "Data Analyst": ["SQL", "Python", "Excel", "Tableau", "Power BI", "Data Visualization", "Google Data Studio", "Statistics", "R", "Business Intelligence"],
    "Data Scientist": ["Python", "R", "SQL", "Machine Learning", "Deep Learning", "TensorFlow", "PyTorch", "Scikit-Learn", "Pandas", "NumPy", "Statistics"],
    "Data Engineer": ["Python", "SQL", "Apache Spark", "Hadoop", "Airflow", "ETL", "PostgreSQL", "AWS", "BigQuery", "Data Warehousing", "Scala"],
    "Machine Learning Engineer": ["Python", "TensorFlow", "PyTorch", "Machine Learning", "Deep Learning", "SQL", "Docker", "Kubernetes", "NLP", "Computer Vision", "MLOps"],
    "Product Manager": ["Product Strategy", "Agile", "Scrum", "Jira", "Product Roadmap", "Market Research", "SQL", "A/B Testing", "User Analytics", "Communication"],
    "Technical Product Manager": ["Product Strategy", "Agile", "Scrum", "SQL", "System Architecture", "API", "Jira", "Software Architecture", "Product Roadmap"],
    "UI/UX Designer": ["Figma", "Adobe XD", "Wireframing", "Prototyping", "User Research", "Design System", "Visual Design", "User Flow", "Interaction Design"],
    "Product Researcher": ["User Research", "Qualitative Research", "Quantitative Research", "Usability Testing", "Interviews", "Data Analysis", "Surveys"],
    "Digital Marketing Specialist": ["SEO", "SEM", "Google Analytics", "Google Ads", "Facebook Ads", "Copywriting", "Content Strategy", "Email Marketing", "A/B Testing"],
    "SEO Specialist": ["SEO", "Google Analytics", "Google Search Console", "Keyword Research", "Link Building", "HTML", "Content Optimization", "SEMrush"],
    "Social Media Manager": ["Social Media Strategy", "Content Creation", "Copywriting", "Canva", "Instagram Marketing", "TikTok Analytics", "Community Management"],
    "Growth Lead": ["Growth Hacking", "User Acquisition", "Data Analysis", "SQL", "A/B Testing", "Digital Marketing", "Product Strategy", "Conversion Rate Optimization"]
}

# Probabilitas Kota di Indonesia
cities = ["Jakarta", "Bandung", "Surabaya", "Yogyakarta", "Tangerang", "Medan", "Bali"]
city_probs = [0.52, 0.15, 0.12, 0.08, 0.07, 0.04, 0.02]

# Gaji Dasar per Kategori dan Level (dalam Rupiah)
base_salaries = {
    "Software Engineering": {"Junior": (8_000_000, 13_000_000), "Mid": (14_000_000, 24_000_000), "Senior": (25_000_000, 50_000_000)},
    "Data & Analytics": {"Junior": (8_500_000, 13_500_000), "Mid": (14_000_000, 25_000_000), "Senior": (26_000_000, 52_000_000)},
    "Product & Design": {"Junior": (7_500_000, 12_000_000), "Mid": (13_000_000, 22_000_000), "Senior": (23_000_000, 45_000_000)},
    "Marketing & Growth": {"Junior": (5_500_000, 9_500_000), "Mid": (10_000_000, 17_000_000), "Senior": (18_000_000, 32_000_000)}
}

# Tipe kerja
work_types = ["On-site", "Hybrid", "Remote"]
work_type_probs = [0.35, 0.45, 0.20]

# Tingkat pengalaman
experience_levels = ["Junior", "Mid", "Senior"]
experience_probs = [0.40, 0.45, 0.15]

# Generate Data
data = []
start_date = datetime.now() - timedelta(days=365) # 1 tahun lalu

for i in range(N_LISTINGS):
    # Dapatkan kategori pekerjaan secara acak
    cat = random.choice(list(job_categories.keys()))
    job_title = random.choice(job_categories[cat])
    
    company = random.choice(companies)
    industry = industries[company]
    
    city = np.random.choice(cities, p=city_probs)
    exp = np.random.choice(experience_levels, p=experience_probs)
    work_type = np.random.choice(work_types, p=work_type_probs)
    
    # Menghitung Gaji dengan variasi acak (ada sedikit faktor lokasi)
    salary_range = base_salaries[cat][exp]
    loc_factor = 1.0
    if city == "Jakarta":
        loc_factor = 1.15
    elif city in ["Bandung", "Surabaya", "Tangerang"]:
        loc_factor = 1.0
    else:
        loc_factor = 0.85 # Yogyakarta, Medan, Bali lebih rendah sedikit biaya hidupnya
        
    salary_min = int(salary_range[0] * loc_factor * random.uniform(0.9, 1.1))
    salary_max = int(salary_range[1] * loc_factor * random.uniform(0.9, 1.1))
    
    # Pastikan kelipatan 100.000 agar rapi
    salary_min = (salary_min // 100000) * 100000
    salary_max = (salary_max // 100000) * 100000
    
    # Pilih 3-6 skill acak dari pool pekerjaan tersebut
    available_skills = skills_pool[job_title]
    k_skills = random.randint(3, 6)
    
    # Tren AI/LLM & Cloud: Jika tanggal postingan mendekati akhir (lebih baru), tambahkan skill AI atau AWS
    random_days = random.randint(0, 365)
    posting_date = start_date + timedelta(days=random_days)
    
    selected_skills = random.sample(available_skills, min(k_skills, len(available_skills)))
    
    # Tambahkan trend: Data Science/ML Engineer di 6 bulan terakhir lebih banyak minta "AI/LLM", "Generative AI", "PyTorch"
    if posting_date > (start_date + timedelta(days=180)):
        if "Machine Learning" in selected_skills or "Data Scientist" == job_title:
            if random.random() > 0.4:
                selected_skills.append("AI/LLM")
        if "Backend Developer" == job_title or "DevOps Engineer" == job_title:
            if random.random() > 0.5 and "AWS" not in selected_skills:
                selected_skills.append("AWS")
        if "Frontend Developer" == job_title:
            if random.random() > 0.4 and "Next.js" not in selected_skills:
                selected_skills.append("Next.js")
                
    # Pastikan unik dan bersihkan spasi
    selected_skills = list(set(selected_skills))
    skills_str = ", ".join(selected_skills)
    
    data.append({
        "job_title": job_title,
        "category": cat,
        "company": company,
        "industry": industry,
        "location": city,
        "experience_level": exp,
        "work_type": work_type,
        "salary_min": salary_min,
        "salary_max": salary_max,
        "salary_average": int((salary_min + salary_max) / 2),
        "skills": skills_str,
        "posting_date": posting_date.strftime("%Y-%m-%d")
    })

# Konversi ke DataFrame
df = pd.DataFrame(data)

# Simpan ke CSV
output_path = os.path.join("c:\\Users\\daffa\\Desktop\\Dashboard Analisis Lowongan Kerja", "lowongan_kerja_indonesia.csv")
df.to_csv(output_path, index=False)

print(f"Dataset berhasil di-generate sebanyak {len(df)} baris di: {output_path}")
print(df.head())
