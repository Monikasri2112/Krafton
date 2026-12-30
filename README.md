# KRAFTON ERP – Round 1 Customizations

## Business Overview

KRAFTON is a made-to-order corrugated box manufacturing business that produces customized packaging boxes based on customer requirements, including dimensions, ply count, paper specifications, flute type, printing requirements and order quantity.

This project extends standard ERPNext functionality to address the specific business requirements of corrugated box manufacturing.

## Business Challenges

- Manual collection of customer specifications.
- Time-consuming and inaccurate cost estimation.
- Difficulty calculating paper consumption and material costs.
- Lack of control over discounts and profit margins.
- Repeated manual entry during quotation creation.
- Manual BOM preparation for customized box orders.

## Customizations

### 1. Customer Requirement Portal

**Problem:**  
Customer requirements are collected manually, which can result in incomplete specifications, communication gaps and incorrect order details.

**Solution:**  
Developed a customer-facing Web Form integrated with the Box Requirement DocType to capture box dimensions, ply count, flute type, quantity, printing requirements and artwork.

**Business Benefits:**
- Centralized customer requirement collection.
- Reduced manual data entry.
- Improved accuracy of customer specifications.

### 2. Intelligent Box Cost Estimation

**Problem:**  
Since corrugated boxes have different dimensions, paper grades and ply configurations, manually calculating material consumption and selling prices is difficult and error-prone.

**Solution:**  
Developed a custom Box Cost Estimate DocType with a Ply Layer child table to automatically calculate:

- Sheet dimensions and surface area.
- Board GSM.
- Paper consumption based on flute factors.
- Material and production costs.
- Suggested selling price.
- Discounted selling price.
- Profit margin and estimated profit.

**Business Benefits:**
- Accurate cost estimation.
- Faster pricing decisions.
- Reduced manual calculation errors.

### 3. Estimate Approval Workflow

**Problem:**  
Without a proper approval process, employees may offer unauthorized discounts or finalize estimates with insufficient profit margins.

**Solution:**  
Implemented an approval workflow for Box Cost Estimate to ensure that estimates are reviewed and approved before quotation creation.

**Business Benefits:**
- Controlled pricing and discounts.
- Improved accountability.
- Prevention of quotations from unapproved estimates.

### 4. Automatic Quotation Creation

**Problem:**  
Manually transferring approved estimation details into ERPNext Quotations leads to repeated data entry, pricing inconsistencies and processing delays.

**Solution:**  
Implemented a custom button to generate a standard ERPNext Quotation directly from an approved Box Cost Estimate using Frappe's document mapping functionality.

**Business Benefits:**
- Eliminates duplicate data entry.
- Maintains consistency between approved estimates and quotations.
- Reduces quotation preparation time.

### 5. Automatic Bill of Materials Generation

**Problem:**  
Every customized corrugated box may require a different combination and quantity of raw materials. Manually preparing BOMs for individual orders is time-consuming and prone to errors.

**Solution:**  
Implemented a Sales Order submission hook that generates a BOM based on the approved Box Cost Estimate and its corresponding paper layer specifications.

The implementation validates order details against the approved requirement and prevents duplicate BOM generation.

**Business Benefits:**
- Accurate raw material planning.
- Reduced manual BOM preparation.
- Improved consistency between sales and manufacturing.
- Better production readiness.

## Business Process Flow

Customer Requirement Portal  
↓  
Box Requirement  
↓  
Box Cost Estimate  
↓  
Internal Approval  
↓  
Quotation  
↓  
Sales Order  
↓  
Automatic BOM Generation

## Custom DocTypes

| DocType | Purpose |
|---|---|
| Box Requirement | Captures customer specifications |
| Box Cost Estimate | Calculates manufacturing cost and selling price |
| Ply Layer | Stores individual paper layer specifications |
   
