output "api_security_group_id" {
  value = aws_security_group.api.id
}

output "rds_security_group_id" {
  value = aws_security_group.rds.id
}

output "api_target_group_arn" {
  value = aws_lb_target_group.api.arn
}

output "alb_dns_name" {
  value = aws_lb.api.dns_name
}

output "waf_arn" {
  value = aws_wafv2_web_acl.api.arn
}
