// Read-only native KPMCore output/regex probe; no installation or device writes.
#include <QCoreApplication>
#include <QJsonDocument>
#include <QJsonObject>
#include <QRegularExpression>
#include <QTextStream>
#include <QThread>
#include <util/externalcommand.h>
#include <fs/ext4.h>

QJsonObject probe()
{
    ExternalCommand command(QStringLiteral("sfdisk"), {QStringLiteral("--version")});
    const bool started = command.run(-1);
    QRegularExpression expression(QStringLiteral("Created a new partition (\\d+)"));
    const bool matches = expression.match(QStringLiteral("/dev/vdb2: Created a new partition 1 of type 'Linux' and of size 16 GiB.")).hasMatch();
    const bool outputValid = command.output().contains(QStringLiteral("util-linux 2.41.5"));
    FS::ext4 fs(0, 32767, -1, QString());
    fs.init();
    QJsonObject report{{"native_command_started", started}, {"exit_code", command.exitCode()},
        {"native_output", command.output()}, {"raw_output_bytes", command.rawOutput().size()},
        {"regex_valid", expression.isValid()}, {"regex_matches_captured_native_line", matches},
        {"ext4_create_supported", fs.supportCreate() == FileSystem::cmdSupportFileSystem},
        {"ext4_check_supported", fs.supportCheck() == FileSystem::cmdSupportFileSystem},
        {"device_writes", false}};
    report.insert("passed", started && command.exitCode() == 0 && outputValid && matches);
    return report;
}

int main(int argc, char **argv)
{
    QCoreApplication app(argc, argv);
    const QJsonObject mainReport = probe();
    QJsonObject workerReport;
    QThread *worker = QThread::create([&workerReport] { workerReport = probe(); });
    QObject::connect(worker, &QThread::finished, &app, &QCoreApplication::quit);
    worker->start();
    app.exec();
    worker->wait();
    delete worker;
    QTextStream(stdout) << QJsonDocument(QJsonObject{{"main_thread", mainReport}, {"worker_thread", workerReport}}).toJson();
    const bool requireExt4 = app.arguments().contains(QStringLiteral("--require-ext4"));
    return mainReport.value("passed").toBool() && workerReport.value("passed").toBool()
        && (!requireExt4 || (mainReport.value("ext4_create_supported").toBool()
                            && workerReport.value("ext4_create_supported").toBool())) ? 0 : 1;
}
