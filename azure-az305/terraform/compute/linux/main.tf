terraform {
  required_providers {
    azurerm = {
      source = "hashicorp/azurerm"
      version = "~> 4.0"
    }
  }
}
variable "resource_group_name" { type = string }
variable "location" { type = string }
variable "subnet_id" { type = string }
variable "ssh_public_key" { type = string }
resource "azurerm_network_interface" "vm" {
  name = "nic-linux-reference"
  location = var.location
  resource_group_name = var.resource_group_name
  ip_configuration {
    name = "internal"
    subnet_id = var.subnet_id
    private_ip_address_allocation = "Dynamic"
  }
}
resource "azurerm_linux_virtual_machine" "vm" {
  name = "vm-linux-ref"
  resource_group_name = var.resource_group_name
  location = var.location
  size = "Standard_B2s"
  admin_username = "azureadmin"
  disable_password_authentication = true
  network_interface_ids = [azurerm_network_interface.vm.id]
  admin_ssh_key {
    username = "azureadmin"
    public_key = var.ssh_public_key
  }
  os_disk {
    caching = "ReadWrite"
    storage_account_type = "StandardSSD_LRS"
  }
  source_image_reference {
    publisher = "Canonical"
    offer = "0001-com-ubuntu-server-jammy"
    sku = "22_04-lts-gen2"
    version = "latest"
  }
  identity { type = "SystemAssigned" }
}
