#pragma once

#include <array>
#include <unistd.h>
#include <QCoreApplication>
#include <QElapsedTimer>
#include <QFile>
#include <QStringList>

// Linux process PSS apportions shared pages; CPU uses one core as 100%.
class Resources {
public:
    QString sample() {
        const std::array<qint64,4> pids{QCoreApplication::applicationPid(),
            qEnvironmentVariableIntValue("RC_SIM_PID"), qEnvironmentVariableIntValue("RC_MAP_PID"),
            qEnvironmentVariableIntValue("RC_LAUNCH_PID")};
        double total = 0;
        qint64 ticks = 0;
        bool complete = true;
        QStringList parts;
        for (int i = 0; i < 4; ++i) {
            QFile memory(QString("/proc/%1/smaps_rollup").arg(pids[i]));
            QFile cpu(QString("/proc/%1/stat").arg(pids[i]));
            double mib = -1;
            if (memory.open(QIODevice::ReadOnly)) {
                for (const auto &line : memory.readAll().split('\n'))
                    if (line.startsWith("Pss:")) mib = line.simplified().split(' ').value(1).toDouble()/1024.;
            }
            if (i < 3) parts << (mib >= 0 ? QString::number(mib, 'f', 0) : QString("待采样"));
            if (mib < 0 || !cpu.open(QIODevice::ReadOnly)) { complete = false; continue; }
            auto stat = cpu.readAll();
            auto fields = stat.mid(stat.lastIndexOf(')') + 2).split(' ');
            if (fields.size() < 13) { complete = false; continue; }
            total += mib;
            ticks += fields[11].toLongLong() + fields[12].toLongLong();
        }
        QString cpu = "待采样";
        if (complete && lastTicks >= 0 && elapsed.elapsed() > 0)
            cpu = QString("%1%").arg(100000. * (ticks-lastTicks) / sysconf(_SC_CLK_TCK) / elapsed.elapsed(), 0, 'f', 0);
        lastTicks = complete ? ticks : -1;
        elapsed.start();
        return QString("内存 PSS (MiB)    仪表盘 %1    MuJoCo %2    建图 %3    合计 %4      CPU %5")
            .arg(parts[0],parts[1],parts[2],complete ? QString::number(total,'f',0) : QString("待采样"),cpu);
    }
private:
    qint64 lastTicks = -1;
    QElapsedTimer elapsed;
};
