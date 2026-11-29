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
variable "resource_group_name" { type = string }
variable "location" { type = string }
variable "address_space" { type = list(string) }
variable "subnets" { type = map(list(string)) }
resource "azurerm_virtual_network" "this" {
  name = var.name
  resource_group_name = var.resource_group_name
  location = var.location
  address_space = var.address_space
}
resource "azurerm_subnet" "this" {
  for_each = var.subnets
  name = each.key
  resource_group_name = var.resource_group_name
  virtual_network_name = azurerm_virtual_network.this.name
  address_prefixes = each.value
  default_outbound_access_enabled = false
}
output "id" { value = azurerm_virtual_network.this.id }
output "subnet_ids" { value = { for k, v in azurerm_subnet.this : k => v.id } }
