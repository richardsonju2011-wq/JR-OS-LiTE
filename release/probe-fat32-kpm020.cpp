// Native FAT32 capability qualification; no devices or mounts are accessed.
#include <QCoreApplication>
#include <QJsonDocument>
#include <QJsonObject>
#include <QTextStream>
#include <QThread>
#include <fs/fat32.h>
QJsonObject probe() {
 FS::fat32 fs(0,32767,-1,QString()); fs.init();
 return {{"create",fs.supportCreate()==FileSystem::cmdSupportFileSystem},
         {"check",fs.supportCheck()==FileSystem::cmdSupportFileSystem},
         {"device_writes",false}};
}
int main(int argc,char **argv) {
 QCoreApplication app(argc,argv);auto main=probe();QJsonObject worker;
 QThread *thread=QThread::create([&worker]{worker=probe();});
 QObject::connect(thread,&QThread::finished,&app,&QCoreApplication::quit);
 thread->start();app.exec();thread->wait();delete thread;
 QTextStream(stdout)<<QJsonDocument(QJsonObject{{"main_thread",main},{"worker_thread",worker}}).toJson();
 bool expected=app.arguments().contains("--require-fat32");
 return main["create"].toBool()==expected && main["check"].toBool()==expected
   && worker["create"].toBool()==expected && worker["check"].toBool()==expected ? 0:1;
}
