import type { AnchorHTMLAttributes, ReactNode } from 'react'

interface ButtonLinkProps extends AnchorHTMLAttributes<HTMLAnchorElement> {
  children: ReactNode
  variant?: 'primary' | 'small' | 'light'
}

function ButtonLink({ children, variant = 'primary', className = '', ...props }: ButtonLinkProps) {
  return <a className={`button button-${variant} ${className}`} {...props}>{children}</a>
}

export default ButtonLink
