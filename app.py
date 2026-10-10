from flask import Flask,render_template,redirect,request,send_file,make_response
import os
from flask_sqlalchemy import SQLAlchemy
from datetime import timedelta,datetime
timeC=datetime.now()+timedelta(days=30)
file_info=[]
ws=Flask(__name__)
#folde & file scaner==============================>
def scaner(url):
    file_info.clear()
    dir_address=os.path.join("/home/taha",url)
    for item in os.listdir(dir_address):
        name=item
        if os.path.isdir(os.path.join(dir_address,item)):
            tf=True
        else:
            tf=False
        file_info.append({'name':name,'typeF':tf,'address':os.path.join(url+'/',item)})
    return file_info
#folde & file scaner for personal======================>
def scanerP(url):
    file_info.clear()
    dir_address=os.path.join("/home/taha/Public/personalspace",url)
    for item in os.listdir(dir_address):
        name=item
        if os.path.isdir(os.path.join(dir_address,item)):
            tf=True
        else:
            tf=False
        file_info.append({'name':name,'typeF':tf,'address':os.path.join('Public/personalspace/'+url+'/',item)})
    return file_info
#scaner format file=================================>
def formats(url):
    filename=url.rsplit('.',1)[-1].lower()
    if filename in ['mp3','m4a']:
        format='audio'
    elif filename in ['mp4','mkv']:
        format='video'
    elif filename in ['pdf']:
        format='doc'
    elif filename in ['png','jpg']:
        format='image'
    else:
        format='unc'
    return format
#DataBase=======================================>
DBAD=os.path.dirname(os.path.abspath(__file__))
DBdir=os.path.join(DBAD,'bikaran-ojsorat.db')
ws.config["SQLALCHEMY_DATABASE_URI"]="sqlite:///"+DBdir
#ws.config["SQLALCHEMY_TRACK_MODIFICATIONS"]=False
db=SQLAlchemy(ws)
class user(db.Model):
    id = db.Column(db.Integer,primary_key=True)
    username=db.Column(db.String,unique=True,nullable=False)
    paswd=db.Column(db.String,nullable=False)
if not os.path.isfile('users.db'):
    with ws.app_context():
        db.create_all()
@ws.route("/")
def index():
    return redirect("/home")
@ws.route("/home")
def home():
    UserI=request.cookies.get('UserI')
    if UserI:
        username=str(user.query.filter_by(id=UserI).first().username)
    else:
        username="register,login|ثبت نام,ورود"
    return render_template('index.html',username=username)
@ws.route("/<path:url>")
def Folders(url=""):
    if url=='Documents':
        file_info=[{'name':'dadashreza','typeF':True,'address':'/Documents/dadashreza'},
		           {'name':'Untitled.pdf','typeF':False,'address':'Documents/Untitled.pdf'},
                   {'name':'justforfun_persian.pdf','typeF':False,'address':'Documents/justforfun_persian.pdf'},
                   {'name':'کارت گرافیک های تایتان انویدیا.pdf','typeF':False,'address':'Documents/کارت گرافیک های تایتان انویدیا.pdf'}]
        return render_template("file.html",items=file_info)
    elif url=='otherfile':
        file_info=[{'name':'فایل های آپلود شده','typeF':True,'address':'Public/uploads'}]
        return render_template("file.html",items=file_info)
    elif url=='Videos/x orginal' or url=='Videos/Movies':
        return "<h1>اوپس!!!  |   متاسفانه اجازه ورود به پوشه را ندارید(احتمالا در حال تعمیر است)</h1>"
    else:
        if len(url.split('/'))<3:
            file_info=scaner(url)
        else:
            ad=url.split('/',1)[1]
            file_info=scaner(ad)
        return render_template("file.html",items=file_info)
@ws.route("/personal/<path:url>")
def personal_space(url=""):
    UserI=request.cookies.get('UserI')
    if UserI:
        if not os.path.isdir(os.path.join('/home/taha/Public/personalspace/',url)):
            os.mkdir(os.path.join('/home/taha/Public/personalspace/',url))
        username=str(user.query.filter_by(id=UserI).first().username)
        file_info=scanerP(url)
        return render_template("filepersonal.html",items=file_info,username=username,dir=url)
    else:
        username="register,login|ثبت نام,ورود"
        return redirect("/login")
    
@ws.route("/fileview/<path:url>")
def Files(url=""):
    return send_file(os.path.join("/home/taha",url),as_attachment=False)
@ws.route("/player/<path:url>")
def player(url=""):
    format=formats(url)
    size=os.path.getsize(os.path.join("/home/taha",url))
    size=size//1048576
    return render_template('fileview.html',url=url,format=format,size=size)
@ws.route("/danload/<path:url>")
def danload(url=""):
    return send_file(os.path.join("/home/taha",url),as_attachment=True)
@ws.route("/upload")
def Upload():
    return render_template('upload.html')
@ws.route("/savefile",methods=['POST'])
def savefile():
    fileupload=request.files["file"]
    fileupload.save(os.path.join("/home/taha/Public",fileupload.filename))
    return redirect("/upload")
@ws.route("/personalupload")
def PersonalUpload():
    return render_template('personalupload.html')
@ws.route("/personalsavefile",methods=['POST'])
def Personalsavefile():
    UserI=request.cookies.get('UserI')
    username=str(user.query.filter_by(id=UserI).first().username)
    fileupload=request.files["file"]
    fileupload.save(os.path.join("/home/taha/Public/personalspace/",(os.path.join(username,fileupload.filename))))
    return redirect("/personalupload")
@ws.route("/login")
def login():
    return render_template('login.html')
@ws.route("/loginuser",methods=["POST"])
def login_user():
    UserN=request.form["username"]
    UserP=request.form["password"]
    if user.query.filter_by(username=UserN).first():
        if UserP==user.query.filter_by(username=UserN).first().paswd:
            res=make_response(redirect("/personal/"+UserN))
            res.set_cookie('UserI',str(user.query.filter_by(username=UserN).first().id),expires=timeC,httponly=True,path='/')
            return res 
        else:
            return "<h1>رمز اشتباه است|The password is incorrect</h1>"
    else:
        return "<h1>نام کاربری وجود ندارد|Username does not exist</h1>"
@ws.route("/register")
def register():
    return render_template("/register.html")
@ws.route("/adduser",methods=["POST"])
def add_user():
    UserN=request.form["username"]
    UserP=request.form["password"]
    if not user.query.filter_by(username=UserN).first():
        db.session.add(user(username=UserN,paswd=UserP))
        db.session.commit()
        res=make_response(redirect("/personal/"+UserN))
        res.set_cookie('UserI',str(user.query.filter_by(username=UserN).first().id),expires=timeC,httponly=True,path='/')
        return res
        
    else:
        return "<h1>نام کاربری تکراری است|The username is duplicate</h1>"