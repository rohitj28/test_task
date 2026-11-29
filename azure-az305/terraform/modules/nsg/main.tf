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
variable "subnet_id" { type = string }
resource "azurerm_network_security_group" "this" {
  name = var.name
  location = var.location
  resource_group_name = var.resource_group_name
  security_rule {
    name = "deny-unapproved-inbound"
    priority = 4096
    direction = "Inbound"
    access = "Deny"
    protocol = "*"
    source_port_range = "*"
    destination_port_range = "*"
    source_address_prefix = "*"
    destination_address_prefix = "*"
  }
}
resource "azurerm_subnet_network_security_group_association" "this" {
  subnet_id = var.subnet_id
  network_security_group_id = azurerm_network_security_group.this.id
}
output "id" { value = azurerm_network_security_group.this.id }
