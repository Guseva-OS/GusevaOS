[Все этапы](../README.md)

# Этапы 801–900

| Номер | Отчёт |
| ---: | --- |
| 900 | [Этап 900 — DEV-04: три RX-дескриптора E1000 под owner-bound VT-d](KERNEL_STAGE_900.md) |
| 899 | [Этап 899 — DEV-04: K8-регрессия после сетевого lease lifecycle](KERNEL_STAGE_899.md) |
| 898 | [Этап 898 — DEV-05: гостевое снятие IPv4 interface и device lease](KERNEL_STAGE_898.md) |
| 897 | [Этап 897 — аудит порядка чек-листа DEV-04](KERNEL_STAGE_897.md) |
| 896 | [Этап 896 — DEV-05: отказ syscall 29 при активном DMA-domain](KERNEL_STAGE_896.md) |
| 895 | [Этап 895 — DEV-05: гостевая QEMU-приёмка syscall 29](KERNEL_STAGE_895.md) |
| 894 | [Этап 894 — DEV-05: безопасный отзыв отдельного device lease](KERNEL_STAGE_894.md) |
| 893 | [Этап 893 — DEV-03/DEV-04: аудит границ аппаратных проверок](KERNEL_STAGE_893.md) |
| 892 | [Этап 892 — DEV-04: контрольная K8-регрессия после E1000 IPv4/UDP ingress](KERNEL_STAGE_892.md) |
| 891 | [Этап 891 — DEV-04: E1000 IPv4/UDP ingress в отдельный CPL3 listener](KERNEL_STAGE_891.md) |
| 890 | [Этап 890 — DEV-04: E1000 fail-closed без Intel VT-d после добавления RX](KERNEL_STAGE_890.md) |
| 889 | [Этап 889 — DEV-04: E1000 RX ring до CPL3 syscall 90](KERNEL_STAGE_889.md) |
| 888 | [Этап 888 — DEV-04: контрольная K8-регрессия после E1000 TX](KERNEL_STAGE_888.md) |
| 887 | [Этап 887 — DEV-04: повторная E1000 TX передача двумя дескрипторами](KERNEL_STAGE_887.md) |
| 886 | [Этап 886 — DEV-04: полный K8 после матрицы owner status](KERNEL_STAGE_886.md) |
| 885 | [Этап 885 — DEV-04: матрица отказа QI recovery по owner status](KERNEL_STAGE_885.md) |
| 884 | [Этап 884 — DEV-04: K8-регрессия после QI owner-index проверок](KERNEL_STAGE_884.md) |
| 883 | [Этап 883 — DEV-04: границы индекса владельца в QI recovery](KERNEL_STAGE_883.md) |
| 882 | [Этап 882 — DEV-04: контрольная K8-регрессия после DMA/QI recovery](KERNEL_STAGE_882.md) |
| 881 | [Этап 881 — DEV-04: проверка BDF по идентичности PCI-аренды](KERNEL_STAGE_881.md) |
| 880 | [Этап 880 — DEV-04: fail-closed при недопустимом owner status](KERNEL_STAGE_880.md) |
| 879 | [Этап 879 — DEV-04: fail-closed при BDF вне PCI-диапазона](KERNEL_STAGE_879.md) |
| 878 | [Этап 878 — DEV-04: fail-closed при превышении ёмкости DMA registry slots](KERNEL_STAGE_878.md) |
| 877 | [Этап 877 — DEV-04: fail-closed при нулевом числе DMA registry slots](KERNEL_STAGE_877.md) |
| 876 | [Этап 876 — DEV-04: отказ recovery при неподдерживаемой версии DMA registry](KERNEL_STAGE_876.md) |
| 875 | [Этап 875 — DEV-04: отказ recovery при неверной сигнатуре DMA registry](KERNEL_STAGE_875.md) |
| 874 | [Этап 874 — DEV-04: stale-generation refusal до QI recovery](KERNEL_STAGE_874.md) |
| 873 | [Этап 873 — DEV-04: K8-регрессия после QI recovery](KERNEL_STAGE_873.md) |
| 872 | [Этап 872 — DEV-04: отказ recovery при несовпадении владельца](KERNEL_STAGE_872.md) |
| 871 | [Этап 871 — DEV-04: однократное восстановление QI после IQE](KERNEL_STAGE_871.md) |
| 870 | [Этап 870 — сверка Control Center и аудит восстановления QI после IQE](KERNEL_STAGE_870.md) |
| 869 | [Этап 869 — диагностика IQE и фиксация отказа QI](KERNEL_STAGE_869.md) |
| 868 | [Этап 868 — общая K8-регрессия после DMA/QI изменений](KERNEL_STAGE_868.md) |
| 867 | [Этап 867 — DEV-04: реальный QEMU IQE при остановке E1000 DMA](KERNEL_STAGE_867.md) |
| 866 | [Этап 866 — DEV-04: отказ принятия QI-квитанции после E1000 TX](KERNEL_STAGE_866.md) |
| 865 | [Этап 865 — DEV-04: передача Ethernet-пакета E1000 через production DMA](KERNEL_STAGE_865.md) |
| 864 | [Этап 864 — DMA teardown при активном VT-d](KERNEL_STAGE_864.md) |
| 863 | [Этап 863 — разделение состояния планировщика и VT-d QI](KERNEL_STAGE_863.md) |
| 862 | [Этап 862 — DEV-04: аудит производственного пути DMA](KERNEL_STAGE_862.md) |
| 861 | [Этап 861 — DEV-04: отказ RO-записи в активном DMA-домене CPL3-владельца](KERNEL_STAGE_861.md) |
| 860 | [Этап 860 — DEV-04: активная EDU DMA под CPL3-владельцем](KERNEL_STAGE_860.md) |
| 859 | [Этап 859 — DEV-04: owner-bound teardown для EDU requester](KERNEL_STAGE_859.md) |
| 858 | [Этап 858 — DEV-04: fail-closed DMA reaper при потере QI base](KERNEL_STAGE_858.md) |
| 857 | [Этап 857 — DEV-04: совместная приёмка EDU QI и общего QI runtime](KERNEL_STAGE_857.md) |
| 856 | [Этап 856 — DEV-04: гостевой lifecycle `p_end → p_reap` для DMA-владельца](KERNEL_STAGE_856.md) |
| 855 | [Этап 855 — DEV-04: холодная активация QI в DMA reaper](KERNEL_STAGE_855.md) |
| 854 | [Этап 854 — DEV-04: QI-квитанция в очистке DMA-владельца](KERNEL_STAGE_854.md) |
| 853 | [Этап 853 — DEV-04: bounded-активация VT-d QI runtime](KERNEL_STAGE_853.md) |
| 852 | [Этап 852 — DEV-04: подготовка kernel-owned VT-d QI буферов](KERNEL_STAGE_852.md) |
| 851 | [Этап 851 — DEV-04: постоянный VT-d base в состоянии ядра](KERNEL_STAGE_851.md) |
| 850 | [Этап 850 — DEV-04: QI receipt для DMA владельца после завершения](KERNEL_STAGE_850.md) |
| 849 | [Этап 849 — DEV-04: отдельное состояние DMA teardown владельца](KERNEL_STAGE_849.md) |
| 848 | [Этап 848 — DEV-04: остановка DMA при завершении владельца](KERNEL_STAGE_848.md) |
| 847 | [Этап 847 — DEV-04: DMA-барьер в `p_reap`](KERNEL_STAGE_847.md) |
| 846 | [Этап 846 — DEV-04: двухфазное завершение device leases](KERNEL_STAGE_846.md) |
| 845 | [Этап 845 — DEV-04: QI teardown после завершения владельца](KERNEL_STAGE_845.md) |
| 844 | [Этап 844 — DEV-04: supervisor teardown после отзыва BAR lease](KERNEL_STAGE_844.md) |
| 843 | [Этап 843 — DEV-04: QI receipt и lease-bound завершение DMA teardown](KERNEL_STAGE_843.md) |
| 842 | [Этап 842 — DEV-04: IOVA teardown через аренду PCI BAR](KERNEL_STAGE_842.md) |
| 841 | [Этап 841 — DEV-04: IOVA mapping через аренду устройства](KERNEL_STAGE_841.md) |
| 840 | [Этап 840 — DEV-04: DMA-домен через аренду PCI BAR](KERNEL_STAGE_840.md) |
| 839 | [Этап 839 — DEV-04: поиск DMA-домена по device identity](KERNEL_STAGE_839.md) |
| 838 | [Этап 838 — DEV-04: аудит runtime call path для QI](KERNEL_STAGE_838.md) |
| 837 | [Этап 837 — DEV-04: GSL asynchronous QI submit](KERNEL_STAGE_837.md) |
| 836 | [Этап 836 — DEV-04: bounded asynchronous QI wait tracking](KERNEL_STAGE_836.md) |
| 835 | [Этап 835 — DEV-04: запрет публикации QI-пары после quarantine](KERNEL_STAGE_835.md) |
| 834 | [Этап 834 — восстановление нативной линковки platform-тестов](KERNEL_STAGE_834.md) |
| 833 | [Этап 833 — DEV-04: отказ переполненному адресу QI completion](KERNEL_STAGE_833.md) |
| 832 | [Этап 832 — DEV-04: гостевой отказ DMA/MMIO alias](KERNEL_STAGE_832.md) |
| 831 | [Этап 831 — DEV-04: гостевой отказ переполненного диапазона DMA-реестра](KERNEL_STAGE_831.md) |
| 830 | [Этап 830 — DEV-04: реестр DMA-доменов не пересекает VT-d MMIO](KERNEL_STAGE_830.md) |
| 829 | [Этап 829 — DEV-04: запрет alias QI-буферов с VT-d MMIO](KERNEL_STAGE_829.md) |
| 828 | [Этап 828 — DEV-04: запрет alias между QI-буферами и DMA-реестром](KERNEL_STAGE_828.md) |
| 827 | [Этап 827 — DEV-04: матрица отказов GSL active Device-TLB preflight](KERNEL_STAGE_827.md) |
| 826 | [Этап 826 — DEV-04: единая GSL-транзакция Device-TLB + WAIT](KERNEL_STAGE_826.md) |
| 825 | [Этап 825 — DEV-04: GSL собирает Device-TLB + WAIT](KERNEL_STAGE_825.md) |
| 824 | [Этап 824 — DEV-04: quarantine при синтетическом ICE после публикации Device-TLB](KERNEL_STAGE_824.md) |
| 823 | [Этап 823 — DEV-04: единая политика FSTS для ошибок QI](KERNEL_STAGE_823.md) |
| 822 | [Этап 822 — DEV-04: проверка аппаратной базы QI ring по активному IQA](KERNEL_STAGE_822.md) |
| 821 | [Этап 821 — DEV-04: синхронная GSL-транзакция global VT-d QI](KERNEL_STAGE_821.md) |
| 820 | [Этап 820 — DEV-04: гостевая проверка fault/status ветки GSL QI WAIT](KERNEL_STAGE_820.md) |
| 819 | [Этап 819 — DEV-04: проверка bounded timeout VT-d QI WAIT](KERNEL_STAGE_819.md) |
| 818 | [Этап 818 — DEV-04: ограниченное ожидание VT-d QI через GSL](KERNEL_STAGE_818.md) |
| 817 | [Этап 817 — DEV-04: ограниченное отключение VT-d QI через GSL](KERNEL_STAGE_817.md) |
| 816 | [Этап 816 — DEV-04: bounded включение QI через GSL](KERNEL_STAGE_816.md) |
| 815 | [Этап 815 — DEV-04: GSL публикует и проверяет VT-d IQA](KERNEL_STAGE_815.md) |
| 814 | [Этап 814 — DEV-04: GSL публикует VT-d IQT через typed MMIO](KERNEL_STAGE_814.md) |
| 813 | [Этап 813 — DEV-04: типизированные GSL MMIO-примитивы](KERNEL_STAGE_813.md) |
| 812 | [Этап 812 — повторная полная GUP1-приёмка на базовом desktop build](KERNEL_STAGE_812.md) |
| 811 | [Этап 811 — DEV-04: активация DMA-домена только по проверенному снимку QI](KERNEL_STAGE_811.md) |
| 810 | [Этап 810 — DEV-04: detach только по квитанции QI в реестре домена](KERNEL_STAGE_810.md) |
| 809 | [Этап 809 — DEV-04: гостевая приёмка GSL IQT в профиле 44](KERNEL_STAGE_809.md) |
| 808 | [Этап 808 — DEV-04: producer QI получает следующий IQT из GSL](KERNEL_STAGE_808.md) |
| 807 | [Этап 807 — DEV-04: общий GSL-пакет VT-d QI](KERNEL_STAGE_807.md) |
| 806 | [Этап 806 — DEV-04: подтверждённый QI WAIT перед teardown DMA](KERNEL_STAGE_806.md) |
| 805 | [Этап 805 — DEV-04: общий GSL-исход для QI WAIT](KERNEL_STAGE_805.md) |
| 804 | [Этап 804 — DEV-04: общий fail-closed путь для bounded Device-TLB WAIT](KERNEL_STAGE_804.md) |
| 803 | [Этап 803 — DEV-04: ограничение зависшего QI WAIT и карантин GSL-домена](KERNEL_STAGE_803.md) |
| 802 | [Этап 802 — FAIL-06: согласование worker page ledger и host acceptance](KERNEL_STAGE_802.md) |
| 801 | [Этап 801 — FAIL-06: CPL0 debug exception (#DB) через trap flag](KERNEL_STAGE_801.md) |
