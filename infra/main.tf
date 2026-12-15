terraform {
  required_providers {
    hcloud = {
      source  = "hetznercloud/hcloud"
      version = "~> 1.50"
    }
  }
}

variable "public_key" {
  type = string
}

variable "server_type" {
  type = string
}

resource "hcloud_ssh_key" "lab" {
  name       = "devops-lab"
  public_key = var.public_key
}

resource "hcloud_server" "lab" {
  name        = "devops-lab"
  image       = "ubuntu-24.04"
  server_type = var.server_type
  ssh_keys    = [hcloud_ssh_key.lab.id]
}

output "address" {
  value = hcloud_server.lab.ipv4_address
}
