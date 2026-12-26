# A.18 用AI处理地图和地理信息
文字能够描述地址，却很难说明一个地点的实际覆盖范围、路线与地理关系。Codex通过地理信息工具，可以利用真实坐标和地图数据执行空间分析，并将结果放回地图中展示。


## 处理空间数据

- [OSGeo/gdal](https://github.com/OSGeo/gdal)  [CLI/Python；★ 6,221；MIT式；第三方组件另查]　读取和转换多种地理数据格式，Codex可用它处理坐标系统、裁剪区域和转换文件。
- [geopandas/geopandas](https://github.com/geopandas/geopandas)  [Python；★ 5,341；BSD-3-Clause]　对带有地理位置和形状的数据进行空间连接、相交、面积及距离等计算。
- [qgis/QGIS](https://github.com/qgis/QGIS)  [Python/桌面GIS；★ 15,050；GPL-2.0]　成熟的地理信息软件，Codex可编写PyQGIS脚本，处理地图图层、空间分析和地图输出。

## 中部：地图及可达范围　左侧：图层　右侧：分析工具


## 制作可交互的地图应用

- [maplibre/maplibre-gl-js](https://github.com/maplibre/maplibre-gl-js)  [JavaScript；★ 12,405；BSD-3-Clause] [许可说明](https://github.com/maplibre/maplibre-gl-js/blob/main/package.json)　在网页显示矢量地图和点、线、面等专题数据，Codex可据此建设可缩放、可查询的地图页面。

## 综合应用

比如想研究一个城区中公共服务设施的覆盖情况，Codex可先利用GDAL转换和整理地图数据，再通过GeoPandas计算服务点与社区等地理对象的空间关系。QGIS适合进一步检查图层、进行路网可达性分析并输出地图，MapLibre则可以将相关结果发布为网页中的交互地图。选用的路网、底图及空间数据需要符合其使用许可。
