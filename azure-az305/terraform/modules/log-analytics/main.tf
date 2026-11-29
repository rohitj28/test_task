terraform {
  required_version = ">= 1.7"
  required_providers {
    azurerm = {
      source = "hashicorp/azurerm"
      version = "~> 4.0"
    }
  }
}
variable "name" { type = string }
variable "location" { type = string }
variable "resource_group_name" { type = string }
resource "azurerm_log_analytics_workspace" "this" {
  name = var.name
  location = var.location
  resource_group_name = var.resource_group_name
  sku = "PerGB2018"
  retention_in_days = 30
}
output "id" { value = azurerm_log_analytics_workspace.this.id }
