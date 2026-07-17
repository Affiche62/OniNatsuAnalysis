import React from 'react';
import { cn } from '../../utils/cn';

type BrandMarkProps = {
  /** Size variant */
  size?: 'sm' | 'md' | 'lg';
  /** Show text label */
  showText?: boolean;
  /** Additional class name */
  className?: string;
};

/**
 * BrandMark — 鬼夏纳财 Logo component
 *
 * Renders the K-line Fox icon + optional text mark.
 * Used in SidebarNav and LoginPage.
 */
export const BrandMark: React.FC<BrandMarkProps> = ({
  size = 'md',
  showText = true,
  className,
}) => {
  const iconSizes = { sm: 28, md: 40, lg: 56 };
  const iconSize = iconSizes[size];

  return (
    <div className={cn('flex items-center gap-2.5', className)}>
      {/* Icon */}
      <div
        className={cn(
          'flex shrink-0 items-center justify-center rounded-2xl bg-primary-gradient text-primary-foreground shadow-[0_12px_28px_var(--nav-brand-shadow)]',
          size === 'sm' ? 'h-9 w-9 rounded-[1rem]' : size === 'lg' ? 'h-14 w-14 rounded-2xl' : 'h-10 w-10 rounded-2xl'
        )}
      >
        <img
          src="/brand/logo.webp"
          alt="鬼夏纳财"
          width={iconSize}
          height={iconSize}
          className="h-full w-full rounded-[inherit] object-contain"
        />
      </div>

      {/* Text */}
      {showText && (
        <div className={cn('flex flex-col', size === 'sm' ? 'gap-0' : 'gap-0.5')}>
          <span
            className={cn(
              'font-bold tracking-wide text-foreground',
              size === 'sm'
                ? 'text-sm leading-none'
                : size === 'lg'
                  ? 'text-xl leading-tight'
                  : 'text-base leading-none'
            )}
          >
            鬼夏纳财
          </span>
          <span
            className={cn(
              'tracking-widest text-muted-foreground',
              size === 'sm'
                ? 'text-[0.55rem] leading-none'
                : size === 'lg'
                  ? 'text-[0.65rem] leading-tight'
                  : 'text-[0.6rem] leading-none'
            )}
          >
            OniNatsuAnalysis
          </span>
        </div>
      )}
    </div>
  );
};
