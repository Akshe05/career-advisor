from django.shortcuts import render
import PyPDF2
from sklearn.feature_extraction.text import CountVectorizer
from tensorflow.python.keras.losses import cosine_similarity
import pandas as pd
import sklearn.metrics.pairwise as pw


# Create your views here.
def predict_role(skills):
    if 'machine learning' in skills or 'deep learning' in skills:
        return "Machine Learning Engineer"
    elif 'django' in skills:
        return "Backend Developer"
    elif 'html' in skills and 'css' in skills:
        return "Frontend Developer"
    elif 'sql' in skills and 'data analysis' in skills:
        return "Data Analyst"
    else:
        return "General Software Developer"

def skill_gap(role, skills):
    role_skills = {
        "Machine Learning Engineer": ['python', 'machine learning', 'deep learning'],
        "Backend Developer": ['python', 'django', 'sql'],
        "Frontend Developer": ['html', 'css', 'javascript'],
        "Data Analyst": ['sql', 'data analysis']
    }
    required=role_skills.get(role,[])
    missing=[skill for skill in required if skill not in skills]
    return missing

def resume(request):
    skills=None
    role = None
    gap = None
    courses = None
    if request.method=="POST":
        file=request.FILES['resume']
        reader=PyPDF2.PdfReader(file)
        text=""
        for page in reader.pages:
            text+=page.extract_text()

        text=text.lower()
        skill_list = [
            'python', 'machine learning', 'data analysis',
            'sql', 'deep learning', 'django', 'html', 'css', 'javascript'
        ]
        skills=[]
        for skill in skill_list:
            if skill in text:
                skills.append(skill)
        role=predict_role(skills)
        gap=skill_gap(role,skills)
        courses=recommend_courses(gap)

        request.session['skills'] = skills
        request.session['role'] = role
        request.session['gap'] = gap
    return render(request,"resume.html",{
        'skills':skills,
        'role': role,
        'gap': gap,
        'courses': courses
    })

def recommend_courses(missing_skills):
    courses = {
        'python': 'Python for Beginners - Udemy',
        'django': 'Django Full Course - YouTube',
        'machine learning': 'Machine Learning by Andrew Ng',
        'deep learning': 'Deep Learning Specialization',
        'sql': 'SQL Bootcamp',
        'html': 'HTML & CSS Crash Course',
        'css': 'CSS Mastery Course',
        'javascript': 'JavaScript Basics Course'
    }

    recommended=[]
    for skill in missing_skills:
        if skill in courses:
            recommended.append(courses[skill])
    return recommended

def chatbot(request):
    response=None
    if request.method=='POST':
        user_input=request.POST['message'].lower()

        skills=request.session.get('skills')
        role=request.session.get('role')
        gap=request.session.get('gap')

        if "career" in user_input and role:
            response=f"You are suitable for {role}"
        elif "learn" in user_input and gap:
            response=f"You should learn:{','.join(gap)}"
        elif "skills" in user_input and skills:
            response=f"Your skills are:{','.join(skills)}"
        else:
            chat_data = pd.read_csv("chatbot.csv")
            chat_data['question'] = chat_data['question'].astype(str)
            vectorizer = CountVectorizer()
            X = vectorizer.fit_transform(chat_data['question'])
            user_vec = vectorizer.transform([user_input])
            similarity = pw.cosine_similarity(user_vec, X).flatten()
            index = similarity.argmax()
            if similarity[index] < 0.3:
                response = "Sorry, I don't understand"
            else:
                response = chat_data.iloc[index]['answer']

    return render(request, 'chatbot.html',{'response':response})
