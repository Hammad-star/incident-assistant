provider "aws" {
  region = var.region
}

variable "region" { default = "ap-southeast-2" }
variable "my_ip" { type = string }


resource "aws_key_pair" "me" {
  key_name   = "incident-tf"
  public_key = file(pathexpand("~/.ssh/incident-tf.pub"))
}

resource "aws_security_group" "app" {
  name = "incident-assistant"
  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["${var.my_ip}/32"]
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_instance" "app" {
  ami                    = data.aws_ami.ubuntu.id
  instance_type          = "t3.micro"
  key_name               = aws_key_pair.me.key_name
  vpc_security_group_ids = [aws_security_group.app.id]
  user_data              = <<-SCRIPT
    #!/bin/bash
    apt-get update
    apt-get install -y docker.io git
    git clone https://github.com/Hammad-star/incident-assistant.git /opt/app
    docker build -t incident-assistant /opt/app
  SCRIPT
  tags = { Name = "incident-assistant" }
}

output "ip" { value = aws_instance.app.public_ip }

data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"] # Canonical, Ubuntu's publisher
  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd-gp3/ubuntu-noble-24.04-amd64-server-*"]
  }
}
