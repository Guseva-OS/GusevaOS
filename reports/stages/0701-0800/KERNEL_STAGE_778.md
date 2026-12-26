# Этап 778 — DEV-04: аудит QEMU ATS/Device-IOTLB

Дата: 28 ноября 2026 года  
Предэтапный Office Git snapshot: `4e22fc48b979e7c010d21b3f039cf616c9fa6f1b`  
Control Center: `DEV-04-660`  
Результат: аудит возможностей QEMU PASS; гостевой Device-TLB и ITE timeout не проверялись. DEV-04 остаётся частичным.

## Результат аудита

Установленный QEMU 11.1.0 принимает профиль q35 с `intel-iommu,caching-mode=on,device-iotlb=on` и `virtio-net-pci,ats=on`. Ограниченный QEMU запуск был остановлен (`-S`), сеть настроена как restricted user backend; QMP подтвердил устройство VirtIO Network и свойства `device-iotlb=true`, `ats=true`. QEMU завершился с кодом 0 и пустым stderr.

Официальная документация QEMU 11.1 описывает `device-iotlb` как возможность для эмулируемого VT-d и указывает использовать её вместе с `ats=on` на устройстве: [QEMU 11.1 invocation reference](https://qemu.readthedocs.io/en/stable-11.1/system/invocation.html#device-options). Это делает VirtIO сеть подходящим кандидатом для следующего гостевого сценария с Device-TLB invalidation descriptor.

## Что не проверялось

Пробный запуск не стартовал гостевую ОС, не отправлял сетевые пакеты и не включал Bus Master. Он не публиковал QI descriptor, поэтому не подтверждает прохождение Device-TLB invalidation, ответ ATS-устройства или `FSTS.ITE`. QEMU конфигурация не предоставляет в свойствах `intel-iommu` отдельного переключателя для задержки/подавления ATS completion. Аппаратный ITE timeout пока требует отдельного воспроизводимого механизма отказа либо физического устройства.

Следующий технический шаг — отдельный test-only профиль ядра: выполнить валидный Device-TLB descriptor для QEMU VirtIO ATS, проверить QI head/completion и трассу; лишь затем выбирать, есть ли безопасный способ воспроизвести неответ для ITE. Не считать само принятие QEMU CLI-параметров доказательством гостевого протокола.

## Артефакты

- Воспроизводимый зонд: `TEMP/stage778-qemu-ats-probe.py`.
- QMP/QOM результат и явные границы: `TEMP/stage778-qemu-ats-probe-report.json`.
- Отчёт, файлы и line counts: инвентарь Stage 778 (материал в рабочем архиве).

Никакие исходники ядра и активный демо-образ не менялись. DEV-04 остаётся частичным: гостевой Device-TLB, аппаратный ITE/timeout, реальная NIC DMA, K8 и физическая приёмка открыты.
