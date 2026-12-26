# A.12 用AI建立个人数字档案
照片、扫描件、发票及其他文档越来越多时，通常比保存更困难的是日后怎样找回。利用专门的图像与档案管理系统，Codex可以帮助整理文件的内容、时间、事件和来源，并建立检索工具。


## 建立可检索的文档和照片库

- [paperless-ngx/paperless-ngx](https://github.com/paperless-ngx/paperless-ngx)  [API/档案管理；★ 49,658；GPL-3.0]　提供文档OCR、分类、标签及搜索能力。Codex可利用REST API查询、整理和分析电子档案。
- [immich-app/immich](https://github.com/immich-app/immich)  [API/客户端；★ 123,931；AGPL-3.0]　自托管的照片与视频管理服务，提供相册、时间线和检索等能力，Codex可在授权范围内利用接口整理影像记录。
- [tesseract-ocr/tesseract](https://github.com/tesseract-ocr/tesseract)  [CLI；★ 78,081；Apache-2.0]　把扫描文件中的文字识别为可检索内容。Codex可批量执行OCR，并结合语言数据处理相应语种。

## 中央：文档卡片　左侧：文档分类　上方：筛选与搜索


## 提取原始文件的元数据

- [exiftool/exiftool](https://github.com/exiftool/exiftool)  [CLI；★ 5,468；GPL-3.0]　可读取照片等文件的日期、相机、方向和其他元数据，Codex可以用它批量检查时间、设备与文件信息。

## 综合应用

如果希望整理过去十年的家庭资料，可让Codex利用ExifTool读取照片拍摄日期，协助在Immich中按时间与事件组织相册；对于纸质文件的扫描件，则利用Tesseract识别文字，送入Paperless-ngx分类管理。Codex还能通过这两个档案系统的接口建设跨资料的查询页面，例如查询某一年出行的照片、票据和相关文档。原文件与索引之间保持明确关联，便于以后返回资料本身。
