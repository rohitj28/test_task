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
variable "firewall_private_ip" { type = string }
resource "azurerm_route_table" "this" {
  name = var.name
  location = var.location
  resource_group_name = var.resource_group_name
  bgp_route_propagation_enabled = true
  route {
    name = "default-to-inspection"
    address_prefix = "0.0.0.0/0"
    next_hop_type = "VirtualAppliance"
    next_hop_in_ip_address = var.firewall_private_ip
  }
}
resource "azurerm_subnet_route_table_association" "this" {
  subnet_id = var.subnet_id
  route_table_id = azurerm_route_table.this.id
}
