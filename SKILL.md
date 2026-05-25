---
name: invoice-automation-nexaforgelab
description: NexaForgeLab 发票自动化 skill。用于邮箱、网页、文件夹中的发票下载、识别、验重、分类、重命名、台账生成、PDF/OFD/图片票据处理和财务交付审计。品牌官网 https://www.deeplab.im/。
category: nexaforgelab_productivity
metadata:
  brand: NexaForgeLab
  homepage: https://www.deeplab.im/
  maturity: commercial_blueprint
  version: "1.0.0"
---

# NexaForgeLab Invoice Automation

## 定位

用于从邮箱、网页系统、下载目录或压缩包中收集发票，提取票据信息，生成台账，并按财务规范归档。

## 支持对象

- PDF 发票、OFD 发票、图片发票、电子回单、行程单。
- QQ 邮箱、企业邮箱、网页报销系统、下载目录。
- 发票台账：XLSX/CSV，包含发票号码、代码、日期、金额、税额、购买方、销售方、来源。

## 合规边界

- 不绕过邮箱登录、验证码、二次验证或企业权限。
- 不自动提交报销、付款或审批。
- 不在日志中输出完整税号、身份证号、银行卡号等敏感信息。

## 标准流程

1. 明确来源：邮箱、网页、文件夹、压缩包。
2. 收集文件：下载附件或扫描目录，保存原始文件。
3. 识别字段：票号、代码、开票日期、金额、税额、购销方、校验码。
4. 验重：按票号、代码、金额、日期、hash 多维判断。
5. 归档：按年月、公司、项目、票据类型重命名和分类。
6. 生成台账：XLSX/CSV，附原文件链接和识别置信度。
7. 抽检：随机打开样本，核对关键字段。

## 商用脚本

- `scripts/invoice_ledger.py`：从本地发票文件生成 JSON/CSV 台账，提取票号、日期、金额、hash、重复项和复核标记。
- `scripts/invoice_reconcile.py`：对发票台账做金额汇总、重复票号、复核项和预期总额差异检查。
- 自检：`python scripts/invoice_ledger.py --self-test`

## 商用增强点

- 失败队列：识别失败、字段冲突、重复疑似、缺少来源单独列出。
- 多来源追踪：同一发票来自多个邮件或网页时合并来源。
- 财务口径：价税合计、税额、不含税金额分别列出。
- 审计包：原始票据、台账、错误清单、处理日志打包。

## 输出

```json
{
  "source": "",
  "invoice_files": [],
  "ledger": "",
  "duplicates": [],
  "failed_items": [],
  "validation": []
}
```
