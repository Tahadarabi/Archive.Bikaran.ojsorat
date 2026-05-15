from flask import Flask,render_template,redirect,request,send_file
import os
file_info=[]
#folde & file scaner==============================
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
#scaner format file=================================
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
ws=Flask(__name__)
@ws.route("/")
def index():
    return redirect("/home")
@ws.route("/home")
def home():
    return render_template('index.html')
@ws.route("/<path:url>")
def Folders(url=""):
    if url=='Documents':
        file_info=[{'name':'dadashreza','typeF':True,'address':'/Documents/dadashreza'},
		           {'name':'Untitled.pdf','typeF':False,'address':'Documents/Untitled.pdf'},
                   {'name':'justforfun_persian.pdf','typeF':False,'address':'Documents/justforfun_persian.pdf'},
                   {'name':'کارت گرافیک های تایتان انویدیا.pdf','typeF':False,'address':'Documents/کارت گرافیک های تایتان انویدیا.pdf'}]
        return render_template("file.html",items=file_info)
    #elif url=='pictures_videos':
        #return redirect("/Videos")
    #elif url=='music':
        #return redirect("/Music")
    #elif url=='installpakage_iso':
        #return redirect("/softwear_&_os")
    elif url=='otherfile':
        file_info=[{'name':'فایل های آپلود شده','typeF':True,'address':'/Public'}]
        return render_template("file.html",items=file_info)
    elif url=='allfile':
        #file_info=[]
        #return render_template("file.html",items=file_info)
        return "فعلا به این بخش احتیاج نیست"
    elif url=='Videos/x orginal' or url=='Videos/Movies':
        return "اوپس!!!  |   متاسفانه اجازه ورود به پوشه را ندارید(احتمالا در حال تعمیر است)"
    else:
        if len(url.split('/'))<3:
            file_info=scaner(url)
        else:
            ad=url.split('/',1)[1]
            file_info=scaner(ad)
        return render_template("file.html",items=file_info)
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